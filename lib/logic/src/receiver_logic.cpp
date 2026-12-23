#include "receiver_logic.h"

namespace logic {

using proto::Packet;
using proto::RxState;
using proto::Type;

namespace {
constexpr uint32_t PASS_ON_LIMIT_MS = 500;  // a copy not sent by now is dropped
constexpr uint32_t RELEASE_CLEAR_MS = 30;   // a FIRE copy must be off the air this long before the release
}  // namespace

// When everyone has heard this command, including those who need the passed-on copy.
uint32_t ReceiverLogic::passedOnEndMs(const Packet &req, uint32_t nowMs) const {
  if (!req.via || req.passedOn) return nowMs;
  return nowMs + proto::TURNAROUND_MS + cfg_.air.longestVia;
}

uint32_t ReceiverLogic::replyTime(const Packet &req, uint32_t nowMs) const {
  uint32_t end = passedOnEndMs(req, nowMs);
  // Broadcasts get one slot per receiver ID so replies don't collide.
  return req.dst == proto::ADDR_ALL ? end + cfg_.id * cfg_.slotMs : end + proto::TURNAROUND_MS;
}

void ReceiverLogic::queuePassOn(const Packet &p, uint32_t endMs) {
  passOn_ = true;
  passOnPacket_ = p;
  passOnPacket_.passedOn = true;
  passOnRxEndMs_ = endMs;
}

bool ReceiverLogic::nextPassOn(uint32_t nowMs, Packet &out) {
  if (!passOn_ || !reached(nowMs, passOnRxEndMs_ + proto::TURNAROUND_MS)) return false;
  passOn_ = false;
  uint32_t waited = nowMs - passOnRxEndMs_;
  if (waited > PASS_ON_LIMIT_MS) return false;
  uint32_t doneMs = nowMs + cfg_.air.longestVia;
  if (passOnPacket_.type == Type::Fire) {
    // The countdown runs from the end of the packet: take off the time it waited
    // here and the time this copy takes to send.
    proto::FirePayload f;
    if (!proto::get(passOnPacket_, f)) return false;
    uint32_t used = waited + cfg_.air.fireVia;
    if (f.countdownMs < used + RELEASE_CLEAR_MS) return false;
    f.countdownMs -= used;
    proto::put(passOnPacket_, f);
    doneMs = nowMs + cfg_.air.fireVia;
  }
  // Sending holds up everything else, and my own release must not be late.
  if (scheduled_ && reached(doneMs + RELEASE_CLEAR_MS, releaseAtMs_)) return false;
  out = passOnPacket_;
  return true;
}

uint8_t ReceiverLogic::armSecondsLeft(uint32_t nowMs) const {
  if (state_ != RxState::Armed || reached(nowMs, armUntilMs_)) return 0;
  return (uint8_t)((armUntilMs_ - nowMs + 999) / 1000);
}

RxState ReceiverLogic::reportedState(bool charged) const {
  // Not charged yet: say so, and the transmitter asks again.
  return state_ == RxState::Armed && !charged ? RxState::Holding : state_;
}

void ReceiverLogic::refresh(Reply &r, uint32_t nowMs, bool charged, uint8_t flags) {
  proto::StatusPayload s;
  if (!r.valid || !proto::get(r.packet, s)) return;
  s.state = reportedState(charged);
  s.flags = flags | (s.flags & proto::STATUS_FLAG_LOW_BATTERY);
  s.armSecondsLeft = armSecondsLeft(nowMs);
  proto::put(r.packet, s);
}

Reply ReceiverLogic::status(const Packet &req, const RxInfo &rx) {
  Reply r;
  r.valid = true;
  r.packet.type = Type::Status;
  r.packet.kit = cfg_.kit;
  r.packet.src = cfg_.id;
  r.packet.dst = proto::ADDR_REMOTE;
  r.packet.seq = req.seq;
  // Back the way it came. After a broadcast every receiver answers direct, in its
  // slot: there is no room for passed-on answers between the slots.
  if (req.dst != proto::ADDR_ALL) r.packet.via = req.via;
  proto::StatusPayload s{};
  s.state = reportedState(rx.charged);
  s.batteryMv = rx.batteryMv;
  s.rssi = (int8_t)(rx.rssi < -128 ? -128 : rx.rssi > 127 ? 127 : rx.rssi);
  s.snrQuarterDb = (int8_t)(rx.snr * 4);
  s.flags = rx.flags | (rx.batteryMv < 3500 ? proto::STATUS_FLAG_LOW_BATTERY : 0);
  s.fwVersion = cfg_.fwVersion;
  s.armSecondsLeft = armSecondsLeft(rx.endMs);
  proto::put(r.packet, s);
  r.sendAtMs = replyTime(req, rx.endMs);
  return r;
}

Reply ReceiverLogic::onPacket(const Packet &p, const RxInfo &rx) {
  Reply none;
  if (p.kit != cfg_.kit) return none;
  const bool passForSender = p.via == cfg_.id && !p.passedOn;

  if (p.src != proto::ADDR_REMOTE) {
    // Another receiver's answer: pass it back only if I just passed on the command
    // it answers, and only once.
    if (passForSender && p.type == Type::Status && p.dst == proto::ADDR_REMOTE && answerFrom_ && p.src == answerFrom_ &&
        p.seq == answerSeq_) {
      answerFrom_ = 0;
      queuePassOn(p, rx.endMs);
    }
    return none;
  }

  // Never send an older message once the transmitter has moved on (ARM off, say).
  if (passOn_ && !p.passedOn && p.seq > passOnPacket_.seq) passOn_ = false;

  bool forMe = p.dst == cfg_.id || p.dst == proto::ADDR_ALL;
  if (p.via == cfg_.id && (p.passedOn || p.dst == cfg_.id)) return none;  // my own copy, or nonsense
  if (!forMe && !passForSender) return none;
  if (p.type == Type::Reset && p.dst != cfg_.id) return none;  // RESET is never broadcast
  if (!replay_.accept(p.seq)) return none;

  if (passForSender) {
    bool one = p.dst != proto::ADDR_ALL;
    bool ok = p.type == Type::Fire || p.type == Type::Disarm || (one && (p.type == Type::Arm || p.type == Type::Ping));
    if (ok) {
      queuePassOn(p, rx.endMs);
      answerFrom_ = one && p.type != Type::Fire ? p.dst : 0;
      answerSeq_ = p.seq;
    }
    if (!forMe) return none;
  }

  tick(rx.endMs);  // disarm first if contact was lost

  switch (p.type) {
    case Type::Ping:
      return status(p, rx);

    case Type::Arm:
      if (state_ != RxState::Released && !scheduled_) {
        state_ = RxState::Armed;
        armUntilMs_ = rx.endMs + cfg_.lostContactMs;
        persist_ = true;
      }
      return status(p, rx);

    case Type::Disarm:
      if (state_ == RxState::Armed && !scheduled_) state_ = RxState::Holding;
      return status(p, rx);

    case Type::Fire: {
      persist_ = true;
      proto::FirePayload f;
      if (!proto::get(p, f)) return none;
      if (scheduled_) return none;  // already counting down: stay quiet until after the release
      if (state_ == RxState::Released) {
        // A copy of the fire we already carried out: repeat FIRED, never pulse again.
        if (firedOnce_ && f.fireId == fireId_) {
          Reply r = fired(rx.endMs, 0, 0);
          r.sendAtMs = replyTime(p, rx.endMs);
          return r;
        }
        return none;
      }
      // Not armed: stay silent so the channel is clear for the remote's FIRE
      // copies. The remote finds out from the missing FIRED and a follow-up PING.
      if (state_ != RxState::Armed || !rx.charged) return none;
      if (f.countdownMs > cfg_.maxCountdownMs) return none;
      scheduled_ = true;
      fireId_ = f.fireId;
      releaseAtMs_ = rx.endMs + f.countdownMs;
      return none;  // FIRED goes out after the release
    }

    case Type::Reset:
      if (state_ == RxState::Released) {
        state_ = RxState::Holding;
        firedOnce_ = false;
      }
      persist_ = true;
      return status(p, rx);

    default:
      return none;
  }
}

bool ReceiverLogic::tick(uint32_t nowMs) {
  if (scheduled_) {
    if (reached(nowMs, releaseAtMs_)) {
      scheduled_ = false;
      state_ = RxState::Released;
      firedOnce_ = true;
      return true;
    }
    return false;  // an accepted FIRE keeps the receiver armed until the release
  }
  if (state_ == RxState::Armed && reached(nowMs, armUntilMs_)) state_ = RxState::Holding;
  return false;
}

Reply ReceiverLogic::fired(uint32_t nowMs, uint16_t batteryBeforeMv, uint16_t batteryMinMv) {
  Reply r;
  r.valid = true;
  r.packet.type = Type::Fired;
  r.packet.kit = cfg_.kit;
  r.packet.src = cfg_.id;
  r.packet.dst = proto::ADDR_REMOTE;
  r.packet.seq = replay_.last();
  if (batteryBeforeMv) {
    lastBefore_ = batteryBeforeMv;
    lastMin_ = batteryMinMv;
  }
  proto::FiredPayload f{fireId_, lastBefore_, lastMin_};
  proto::put(r.packet, f);
  r.sendAtMs = nowMs + cfg_.id * cfg_.slotMs;
  return r;
}

void ReceiverLogic::supplyFault() {
  if (state_ == RxState::Armed && !scheduled_) state_ = RxState::Holding;
}

void ReceiverLogic::releaseFailed() {
  if (state_ != RxState::Released) return;
  state_ = RxState::Holding;
  firedOnce_ = false;
}

void ReceiverLogic::localReset() {
  if (state_ == RxState::Released) {
    state_ = RxState::Holding;
    firedOnce_ = false;
  }
}

}  // namespace logic
