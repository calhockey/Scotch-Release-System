#include "remote_logic.h"

namespace logic {

using proto::Packet;
using proto::RxState;
using proto::Type;

const char *phaseName(Phase p) {
  switch (p) {
    case Phase::Idle: return "IDLE";
    case Phase::Arming: return "ARMING";
    case Phase::Armed: return "ARMED";
    case Phase::Firing: return "FIRING";
    case Phase::Collecting: return "CHECKING";
    case Phase::Done: return "DONE";
    case Phase::Disarming: return "DISARMING";
  }
  return "?";
}

const char *resultName(Result r) {
  switch (r) {
    case Result::None: return "";
    case Result::Pending: return "...";
    case Result::Armed: return "ARMED";
    case Result::Fired: return "FIRED";
    case Result::Failed: return "FAILED";
  }
  return "?";
}

const char *rowWord(const ReceiverRow &r) {
  if (r.supplyFault) return "FAULT";
  if (r.result != Result::None) return resultName(r.result);
  if (r.capLive && r.state == proto::RxState::Holding) return "LIVE";
  return proto::stateName(r.state);
}

RemoteLogic::RemoteLogic(const RemoteConfig &cfg, uint32_t firstSeq) : cfg_(cfg), seq_(firstSeq) {
  if (cfg_.receiverCount > MAX_RECEIVERS) cfg_.receiverCount = MAX_RECEIVERS;
  for (int i = 0; i < cfg_.receiverCount; ++i) rows_[i].id = cfg_.receiverIds[i];
}

ReceiverRow *RemoteLogic::row(uint8_t id) {
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].id == id) return &rows_[i];
  return nullptr;
}

uint32_t RemoteLogic::broadcastWaitMs() const {
  uint8_t maxId = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && rows_[i].id > maxId) maxId = rows_[i].id;
  return cfg_.airtimeMs + (maxId + 1) * cfg_.slotMs + cfg_.airtimeMs;
}

Packet RemoteLogic::make(Type t, uint8_t dst) {
  Packet p;
  p.type = t;
  p.kit = cfg_.kit;
  p.src = proto::ADDR_REMOTE;
  p.dst = dst;
  p.seq = ++seq_;
  return p;
}

void RemoteLogic::cycleTarget() {
  if (phase_ != Phase::Idle && phase_ != Phase::Done) return;
  if (target_ == TARGET_ALL) {
    target_ = cfg_.receiverCount ? rows_[0].id : TARGET_ALL;
    return;
  }
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    if (rows_[i].id == target_) {
      target_ = (i + 1 < cfg_.receiverCount) ? rows_[i + 1].id : TARGET_ALL;
      return;
    }
  }
  target_ = TARGET_ALL;
}

void RemoteLogic::startRound(Phase phase, uint32_t nowMs) {
  phase_ = phase;
  firstSent_ = false;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    r.targeted = target_ == TARGET_ALL || r.id == target_;
    r.attempts = 0;
    if (r.targeted) r.result = Result::Pending;
  }
  busyUntilMs_ = nowMs;
}

void RemoteLogic::armSwitch(bool on, uint32_t nowMs) {
  armSwitchOn_ = on;
  if (!on) {
    armSwitchSeenOff_ = true;
    if (phase_ == Phase::Arming || phase_ == Phase::Armed) {
      phase_ = Phase::Disarming;
      disarmCopies_ = 0;
      busyUntilMs_ = nowMs;
    } else if (phase_ == Phase::Done) {
      phase_ = Phase::Idle;
    }
    return;
  }
  if (!armSwitchSeenOff_) return;  // on at power-up: ignore until it has been off
  if (phase_ != Phase::Idle && phase_ != Phase::Done) return;
  startRound(Phase::Arming, nowMs);
  armSentMs_ = nowMs;
}

bool RemoteLogic::fireAllowed(uint32_t nowMs) const {
  if (phase_ != Phase::Armed || !armSwitchOn_) return false;
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && rows_[i].result != Result::Armed) return false;
  // The release instant must land inside every receiver's arm window.
  return !reached(nowMs + cfg_.fireLeadMs + 500, armSentMs_ + cfg_.armWindowMs);
}

bool RemoteLogic::fireButton(uint32_t nowMs) {
  if (!fireAllowed(nowMs)) return false;
  phase_ = Phase::Firing;
  releaseAtMs_ = nowMs + cfg_.fireLeadMs;
  fireId_ = seq_ + 1;  // the first FIRE copy's sequence number
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    if (rows_[i].targeted) {
      rows_[i].result = Result::Pending;
      rows_[i].attempts = 0;
    }
  }
  busyUntilMs_ = nowMs;
  return true;
}

void RemoteLogic::ping(uint32_t nowMs) {
  if (phase_ != Phase::Idle && phase_ != Phase::Done) return;
  pingPending_ = true;
  (void)nowMs;
}

void RemoteLogic::onPacket(const Packet &p, int16_t rssi, float snr, uint32_t nowMs) {
  if (p.kit != cfg_.kit || p.dst != proto::ADDR_REMOTE) return;
  ReceiverRow *r = row(p.src);
  if (!r) return;
  r->heard = true;
  r->lastHeardMs = nowMs;
  r->rssiDown = rssi;
  r->snrDown = snr;

  proto::StatusPayload s;
  proto::FiredPayload f;
  if (proto::get(p, s)) {
    r->state = s.state;
    r->batteryMv = s.batteryMv;
    r->lowBattery = s.flags & proto::STATUS_FLAG_LOW_BATTERY;
    r->supplyFault = s.flags & proto::STATUS_FLAG_SUPPLY_FAULT;
    r->capLive = s.flags & proto::STATUS_FLAG_CAP_LIVE;
    r->rssiUp = s.rssi;
    r->snrUp = s.snrQuarterDb / 4.0f;
    if (!r->targeted) return;
    if (phase_ == Phase::Arming && s.state == RxState::Armed) r->result = Result::Armed;
    if (phase_ == Phase::Collecting) {
      // Follow-up PING after a missing FIRED: the state is the truth.
      r->result = s.state == RxState::Released ? Result::Fired : Result::Failed;
    }
  } else if (proto::get(p, f)) {
    r->state = RxState::Released;
    r->batteryMv = f.batteryBeforeMv;
    r->firedBatteryMinMv = f.batteryMinMv;
    if (r->targeted && f.fireId == fireId_ &&
        (phase_ == Phase::Collecting || phase_ == Phase::Firing || phase_ == Phase::Done))
      r->result = Result::Fired;
  }
}

bool RemoteLogic::retryNext(Type t, uint32_t nowMs, Packet &out) {
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    if (r.targeted && r.result == Result::Pending && r.attempts < cfg_.maxAttempts) {
      r.attempts++;
      out = make(t, r.id);
      busyUntilMs_ = nowMs + unicastWaitMs();
      return true;
    }
  }
  return false;
}

void RemoteLogic::finishArming() {
  bool all = true;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    if (!rows_[i].targeted) continue;
    if (rows_[i].result == Result::Pending) rows_[i].result = Result::Failed;
    if (rows_[i].result != Result::Armed) all = false;
  }
  (void)all;  // fireAllowed() checks every row; the operator sees which failed
  phase_ = Phase::Armed;
}

void RemoteLogic::finishCollecting() {
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && rows_[i].result == Result::Pending) rows_[i].result = Result::Failed;
  phase_ = Phase::Done;
}

bool RemoteLogic::nextTx(uint32_t nowMs, Packet &out) {
  if (!reached(nowMs, busyUntilMs_)) return false;
  uint8_t dst = target_;

  switch (phase_) {
    case Phase::Idle:
    case Phase::Done:
      if (!pingPending_) return false;
      pingPending_ = false;
      for (int i = 0; i < cfg_.receiverCount; ++i)
        rows_[i].targeted = target_ == TARGET_ALL || rows_[i].id == target_;
      out = make(Type::Ping, dst);
      busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs());
      return true;

    case Phase::Arming:
      if (!firstSent_) {
        firstSent_ = true;
        out = make(Type::Arm, dst);
        for (int i = 0; i < cfg_.receiverCount; ++i)
          if (rows_[i].targeted) rows_[i].attempts = 1;
        busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs());
        return true;
      }
      if (retryNext(Type::Arm, nowMs, out)) return true;
      finishArming();
      return false;

    case Phase::Firing: {
      // Last copy must finish arriving before the release instant.
      uint32_t lastStart = releaseAtMs_ - cfg_.airtimeMs - 50;
      if (reached(nowMs, lastStart)) {
        phase_ = Phase::Collecting;
        firstSent_ = false;
        busyUntilMs_ = releaseAtMs_ + cfg_.pulseMs + broadcastWaitMs();
        return false;
      }
      out = make(Type::Fire, dst);
      proto::FirePayload f{fireId_, (uint16_t)(releaseAtMs_ - (nowMs + cfg_.airtimeMs))};
      proto::put(out, f);
      busyUntilMs_ = nowMs + cfg_.airtimeMs + cfg_.fireGapMs;
      return true;
    }

    case Phase::Collecting:
      // Anyone without a FIRED gets asked for STATUS.
      if (retryNext(Type::Ping, nowMs, out)) return true;
      finishCollecting();
      return false;

    case Phase::Disarming:
      if (disarmCopies_ < 2) {
        disarmCopies_++;
        out = make(Type::Disarm, dst);
        busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs());
        return true;
      }
      phase_ = Phase::Idle;
      for (int i = 0; i < cfg_.receiverCount; ++i)
        if (rows_[i].targeted) rows_[i].result = Result::None;
      return false;

    default:
      return false;
  }
}

}  // namespace logic
