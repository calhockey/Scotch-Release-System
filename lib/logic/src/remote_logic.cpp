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
    r.attempts = r.missed = 0;
    if (r.targeted) r.result = Result::Pending;
  }
  askedId_ = 0;
  busyUntilMs_ = nowMs;
}

void RemoteLogic::armSwitch(bool on, uint32_t nowMs) {
  armSwitchOn_ = on;
  if (!on) {
    armSwitchSeenOff_ = true;
    if (phase_ == Phase::Arming || phase_ == Phase::Armed) {
      startDisarm(nowMs);
    } else if (phase_ == Phase::Done) {
      // A receiver that missed FIRE is still armed.
      bool allFired = true;
      for (int i = 0; i < cfg_.receiverCount; ++i)
        if (rows_[i].targeted && rows_[i].result != Result::Fired) allFired = false;
      if (allFired)
        phase_ = Phase::Idle;
      else
        startDisarm(nowMs);
    }
    return;
  }
  if (!armSwitchSeenOff_) return;  // on at power-up: ignore until it has been off
  if (phase_ != Phase::Idle && phase_ != Phase::Done && phase_ != Phase::Disarming) return;
  startRound(Phase::Arming, nowMs);
}

void RemoteLogic::startDisarm(uint32_t nowMs) {
  phase_ = Phase::Disarming;
  disarmCopies_ = 0;
  askedId_ = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    if (!r.targeted || r.result == Result::Fired) continue;
    r.result = Result::Pending;
    r.attempts = 0;
  }
  busyUntilMs_ = nowMs;
}

bool RemoteLogic::fireAllowed(uint32_t nowMs) const {
  if (phase_ != Phase::Armed || !armSwitchOn_) return false;
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && !armedFor(rows_[i], nowMs)) return false;
  return true;
}

bool RemoteLogic::armedFor(const ReceiverRow &r, uint32_t nowMs) const {
  return r.result == Result::Armed && !reached(nowMs + cfg_.fireLeadMs + 500, r.armedUntilMs);
}

// Work out who counts as armed right now, and with it the phase (the ARMED light).
void RemoteLogic::updateArmed(uint32_t nowMs) {
  bool all = true;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    if (!r.targeted) continue;
    if (r.result == Result::Armed && !armedFor(r, nowMs)) r.result = Result::Pending;
    if (r.missed >= cfg_.maxAttempts) r.result = Result::Failed;
    if (r.result != Result::Armed) all = false;
  }
  phase_ = all ? Phase::Armed : Phase::Arming;
}

// Who to send ARM to next: one still to answer, or one whose answer is getting
// old. The two take turns, so a dead receiver can't make the others lapse.
ReceiverRow *RemoteLogic::nextToArm(uint32_t nowMs) {
  ReceiverRow *waiting = nullptr, *oldest = nullptr;
  int waitingAt = 0;
  for (int k = 0; k < cfg_.receiverCount; ++k) {
    int i = (armCursor_ + k) % cfg_.receiverCount;
    ReceiverRow &r = rows_[i];
    if (!r.targeted) continue;
    if (r.result != Result::Armed || r.missed) {
      // Its solenoid supply keeps failing: stop switching it on.
      bool givenUp = r.supplyFault && r.attempts >= cfg_.maxAttempts;
      if (!waiting && !givenUp) {
        waiting = &r;
        waitingAt = i;
      }
    } else if (!oldest || !reached(r.confirmedMs, oldest->confirmedMs)) {
      oldest = &r;
    }
  }
  if (oldest && !reached(nowMs, oldest->confirmedMs + (waiting ? cfg_.renewWhileWaitingMs : cfg_.renewMs)))
    oldest = nullptr;
  ReceiverRow *next = waiting && !(renewTurn_ && oldest) ? waiting : oldest;
  if (next && next == waiting) armCursor_ = waitingAt + 1;
  renewTurn_ = next == waiting;
  return next;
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
    if (phase_ == Phase::Arming || phase_ == Phase::Armed) {
      if (s.state == RxState::Armed) {
        r->result = Result::Armed;
        r->missed = 0;
        r->confirmedMs = nowMs;
        // Its own count, rounded up to a second when it started this reply.
        r->armedUntilMs = nowMs + s.armSecondsLeft * 1000u - 1000u - cfg_.airtimeMs;
      } else if (r->result == Result::Armed) {
        r->result = Result::Pending;  // it has disarmed itself
      }
      if (r->id == askedId_) busyUntilMs_ = nowMs;  // no need to wait any longer
    }
    // A receiver still charging says HOLDING, but with seconds left: not disarmed.
    if ((phase_ == Phase::Disarming || phase_ == Phase::Idle) && s.state != RxState::Armed && !s.armSecondsLeft)
      r->result = Result::None;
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

static int attentionRank(const ReceiverRow &r) {
  if (r.supplyFault) return 0;
  if (r.result == Result::Failed) return 1;
  if (r.result == Result::Pending) return 2;
  if (r.capLive && r.state == RxState::Holding) return 3;
  if (!r.heard) return 4;
  if (r.lowBattery) return 5;
  return 6;
}

int RemoteLogic::attentionOrder(int *out, int cap) const {
  int n = 0;
  for (int rank = 0; rank <= 6; ++rank)
    for (int i = 0; i < cfg_.receiverCount && n < cap; ++i)
      if (attentionRank(rows_[i]) == rank) out[n++] = i;
  return n;
}

int RemoteLogic::countState(RxState s) const {
  int n = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i) n += rows_[i].heard && rows_[i].state == s;
  return n;
}

int RemoteLogic::countTargeted() const {
  int n = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i) n += rows_[i].targeted;
  return n;
}

int RemoteLogic::countResult(Result r) const {
  int n = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i) n += rows_[i].result == r;
  return n;
}

void RemoteLogic::finishCollecting(uint32_t nowMs) {
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && rows_[i].result == Result::Pending) rows_[i].result = Result::Failed;
  phase_ = Phase::Done;
  if (!armSwitchOn_) armSwitch(false, nowMs);  // switched off during the release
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
    case Phase::Armed: {
      if (!firstSent_) {
        firstSent_ = true;
        out = make(Type::Arm, dst);
        for (int i = 0; i < cfg_.receiverCount; ++i)
          if (rows_[i].targeted) rows_[i].attempts = rows_[i].missed = 1;
        busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs());
        return true;
      }
      updateArmed(nowMs);
      ReceiverRow *r = nextToArm(nowMs);
      askedId_ = r ? r->id : 0;
      if (!r) return false;
      r->attempts++;
      r->missed++;
      out = make(Type::Arm, r->id);
      busyUntilMs_ = nowMs + unicastWaitMs();
      return true;
    }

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
      finishCollecting(nowMs);
      return false;

    case Phase::Disarming:
      if (disarmCopies_ < 2) {
        disarmCopies_++;
        out = make(Type::Disarm, dst);
        if (dst != TARGET_ALL)
          busyUntilMs_ = nowMs + unicastWaitMs();
        else if (disarmCopies_ < 2)
          // Straight after the first, before receiver 1's reply slot: waiting for
          // every reply first would take 12 s with 40 receivers.
          busyUntilMs_ = nowMs + cfg_.airtimeMs + 20;
        else
          busyUntilMs_ = nowMs + broadcastWaitMs();
        return true;
      }
      if (retryNext(Type::Disarm, nowMs, out)) return true;
      // Still no answer: leave it showing FAILED. It disarms itself once it has
      // heard nothing for a while.
      for (int i = 0; i < cfg_.receiverCount; ++i)
        if (rows_[i].targeted && rows_[i].result == Result::Pending) rows_[i].result = Result::Failed;
      phase_ = Phase::Idle;
      return false;

    default:
      return false;
  }
}

}  // namespace logic
