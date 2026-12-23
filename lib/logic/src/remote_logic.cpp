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
  if (r.pinNotHome && r.state == proto::RxState::Holding) return "FIX PIN";
  if (r.result != Result::None) return resultName(r.result);
  if (r.capLive && r.state == proto::RxState::Holding) return "LIVE";
  // The receiver knows that its release worked, not that it fell.
  if (r.state == proto::RxState::Released) return resultName(Result::Fired);
  return proto::stateName(r.state);
}

RemoteLogic::RemoteLogic(const RemoteConfig &cfg, uint32_t firstSeq) : cfg_(cfg), seq_(firstSeq), roundSeq_(firstSeq) {
  if (cfg_.receiverCount > MAX_RECEIVERS) cfg_.receiverCount = MAX_RECEIVERS;
  for (int i = 0; i < cfg_.receiverCount; ++i) rows_[i].id = cfg_.receiverIds[i];
}

ReceiverRow *RemoteLogic::row(uint8_t id) {
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].id == id) return &rows_[i];
  return nullptr;
}

const ReceiverRow *RemoteLogic::find(uint8_t id) const {
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].id == id) return &rows_[i];
  return nullptr;
}

// ---- Passing messages along ---------------------------------------------------

uint32_t RemoteLogic::firePairMs() const {
  return 2 * cfg_.air.fireVia + proto::TURNAROUND_MS + 40;
}

int RemoteLogic::maxHelpers() const {
  int n = (int)((cfg_.maxFireLeadMs - cfg_.air.fire - 50) / (FIRE_PASSES * firePairMs()));
  return n > MAX_HELPERS ? MAX_HELPERS : n;
}

int RemoteLogic::helpers(uint8_t *out) const {
  int n = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    if (!rows_[i].targeted || !rows_[i].via) continue;
    bool seen = false;
    for (int k = 0; k < n; ++k) seen |= out[k] == rows_[i].via;
    if (!seen && n < MAX_HELPERS) out[n++] = rows_[i].via;
  }
  return n;
}

uint32_t RemoteLogic::fireLeadMs() const {
  uint8_t h[MAX_HELPERS];
  uint32_t need = helpers(h) * FIRE_PASSES * firePairMs() + cfg_.air.fire + 50;
  return need > cfg_.fireLeadMs ? need : cfg_.fireLeadMs;
}

// The n-th choice of receiver to reach r through, counting round and round: first
// the ones already helping others, because every extra one makes the FIRE countdown
// longer, then the nearest by ID. 0 if nobody can.
uint8_t RemoteLogic::neighbourFor(const ReceiverRow &r, int n) const {
  uint8_t order[MAX_RECEIVERS];
  uint8_t used[MAX_HELPERS];
  int usedCount = helpers(used), count = 0;
  bool roomForMore = usedCount < maxHelpers();
  for (int pass = 0; pass < 2; ++pass) {
    int start = count;
    for (int i = 0; i < cfg_.receiverCount; ++i) {
      const ReceiverRow &c = rows_[i];
      if (c.id == r.id || c.via || !c.answersDirect || (c.targeted && c.silent > 1)) continue;
      bool helping = false;
      for (int k = 0; k < usedCount; ++k) helping |= used[k] == c.id;
      if (helping != (pass == 0) || (pass == 1 && !roomForMore)) continue;
      int at = count++;  // insertion sort by distance along the line
      int d = c.id > r.id ? c.id - r.id : r.id - c.id;
      while (at > start) {
        int e = order[at - 1] > r.id ? order[at - 1] - r.id : r.id - order[at - 1];
        if (e <= d) break;
        order[at] = order[at - 1];
        --at;
      }
      order[at] = c.id;
    }
  }
  return count ? order[n % count] : 0;
}

// Which way to ask r, after this many asks in a row without an answer.
uint8_t RemoteLogic::routeFor(ReceiverRow &r, int unanswered) {
  // A missed answer or two is usually just a lost packet. Changing over too soon
  // would leave more and more helpers in use, and a longer countdown.
  if (r.via && unanswered < cfg_.directTries) return r.via;
  if (unanswered < (r.heardDirect && phase_ != Phase::Disarming ? cfg_.maxAttempts : cfg_.directTries)) {
    // Switching off: it may have armed through someone although its answer was lost.
    return phase_ == Phase::Disarming && unanswered > 0 ? r.lastTriedVia : 0;
  }
  int n = r.neighbourTries++;
  if (n % 3 == 2) return 0;  // it may hear us again
  return neighbourFor(r, n - n / 3);
}

uint32_t RemoteLogic::broadcastWaitMs() const {
  uint8_t maxId = 0;
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && rows_[i].id > maxId) maxId = rows_[i].id;
  return cfg_.air.longest + (maxId + 1) * cfg_.slotMs + cfg_.air.longest;
}

Packet RemoteLogic::make(Type t, uint8_t dst, uint8_t via) {
  Packet p;
  p.type = t;
  p.kit = cfg_.kit;
  p.src = proto::ADDR_REMOTE;
  p.dst = dst;
  p.via = via;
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

void RemoteLogic::targetAll() {
  if (phase_ == Phase::Idle || phase_ == Phase::Done) target_ = TARGET_ALL;
}

bool RemoteLogic::radioGap(uint32_t nowMs) const {
  if (phase_ == Phase::Firing) return false;
  if (phase_ == Phase::Collecting && !reached(nowMs, releaseAtMs_)) return true;
  return reached(nowMs, busyUntilMs_);
}

void RemoteLogic::startRound(Phase phase, uint32_t nowMs) {
  phase_ = phase;
  firstSent_ = false;
  roundSeq_ = seq_;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    r.targeted = target_ == TARGET_ALL || r.id == target_;
    r.attempts = r.missed = r.silent = r.neighbourTries = 0;
    r.via = r.lastTriedVia = 0;  // direct first, every time
    // Whoever is part of this round shows it in this round.
    if (r.targeted) r.heardDirect = r.answersDirect = false;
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
  roundSeq_ = seq_;
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    if (!r.targeted || r.result == Result::Fired) continue;
    r.result = Result::Pending;
    r.attempts = r.neighbourTries = 0;
  }
  busyUntilMs_ = nowMs;
}

bool RemoteLogic::fireAllowed(uint32_t nowMs) const {
  if (phase_ != Phase::Armed || !armSwitchOn_) return false;
  uint32_t lead = fireLeadMs();
  for (int i = 0; i < cfg_.receiverCount; ++i)
    if (rows_[i].targeted && !armedFor(rows_[i], nowMs, lead)) return false;
  return true;
}

bool RemoteLogic::armedFor(const ReceiverRow &r, uint32_t nowMs, uint32_t leadMs) const {
  return r.result == Result::Armed && !reached(nowMs + leadMs + 500, r.armedUntilMs);
}

// Work out who counts as armed right now, and with it the phase (the ARMED light).
void RemoteLogic::updateArmed(uint32_t nowMs) {
  bool all = true;
  uint32_t lead = fireLeadMs();
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    ReceiverRow &r = rows_[i];
    if (!r.targeted) continue;
    const ReceiverRow *helper = r.via ? find(r.via) : nullptr;
    if (helper && (helper->via || !helper->answersDirect)) {
      // Its helper no longer hears us itself: find another way before FIRE.
      r.via = 0;
      if (r.result == Result::Armed) r.result = Result::Pending;
    }
    if (r.result == Result::Armed && !armedFor(r, nowMs, lead)) r.result = Result::Pending;
    if (r.missed >= cfg_.maxAttempts) r.result = Result::Failed;
    if (r.silent >= cfg_.maxAttempts) r.answersDirect = false;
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
  releaseAtMs_ = nowMs + fireLeadMs();
  fireTurn_ = 0;
  roundSeq_ = seq_;
  fireId_ = seq_ + 1;  // the first FIRE copy's sequence number
  for (int i = 0; i < cfg_.receiverCount; ++i) {
    if (rows_[i].targeted) {
      rows_[i].result = Result::Pending;
      rows_[i].attempts = rows_[i].neighbourTries = 0;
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
  // A reply carries the number of the command it answers. Ignore an old one, so
  // that a late or recorded "armed" never counts.
  if (p.seq <= roundSeq_ || p.seq > seq_ || p.seq < r->lastReplySeq) return;
  r->lastReplySeq = p.seq;
  r->heard = true;
  r->lastHeardMs = nowMs;
  if (!p.passedOn) {  // a passed-on copy's signal is the helper's
    r->rssiDown = rssi;
    r->snrDown = snr;
  }

  proto::StatusPayload s;
  proto::FiredPayload f;
  if (proto::get(p, s)) {
    r->state = s.state;
    r->batteryMv = s.batteryMv;
    r->lowBattery = s.flags & proto::STATUS_FLAG_LOW_BATTERY;
    r->supplyFault = s.flags & proto::STATUS_FLAG_SUPPLY_FAULT;
    r->pinNotHome = s.flags & proto::STATUS_FLAG_PIN_NOT_HOME;
    r->capLive = s.flags & proto::STATUS_FLAG_CAP_LIVE;
    r->rssiUp = s.rssi;
    r->snrUp = s.snrQuarterDb / 4.0f;
    if (!p.via) r->heardDirect = r->answersDirect = true;
    if (!r->targeted) return;
    if (phase_ == Phase::Arming || phase_ == Phase::Armed) {
      r->via = p.via;  // this way works, even if it is still charging
      r->silent = r->neighbourTries = 0;
      if (s.state == RxState::Armed) {
        r->result = Result::Armed;
        r->missed = 0;
        r->confirmedMs = nowMs;
        // Its own count, rounded up to a second when it started this reply.
        r->armedUntilMs = nowMs + s.armSecondsLeft * 1000u - 1000u - cfg_.air.longest;
        if (p.passedOn) r->armedUntilMs -= 2 * (cfg_.air.longestVia + proto::TURNAROUND_MS);
      } else if (r->result == Result::Armed) {
        r->result = Result::Pending;  // it has disarmed itself
      }
      if (r->id == askedId_) {
        // No need to wait any longer, except for the copy of an answer we caught direct.
        bool copyComing = p.via && !p.passedOn;
        busyUntilMs_ = copyComing ? nowMs + cfg_.air.longestVia + 2 * proto::TURNAROUND_MS : nowMs;
      }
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
      uint8_t via = routeFor(r, r.attempts);
      r.attempts++;
      out = make(t, r.id, via);
      busyUntilMs_ = nowMs + unicastWaitMs(via);
      return true;
    }
  }
  return false;
}

static int attentionRank(const ReceiverRow &r) {
  if (r.supplyFault || (r.pinNotHome && r.state == RxState::Holding)) return 0;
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
      busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs(0));
      return true;

    case Phase::Arming:
    case Phase::Armed: {
      if (!firstSent_) {
        firstSent_ = true;
        out = make(Type::Arm, dst);
        for (int i = 0; i < cfg_.receiverCount; ++i)
          if (rows_[i].targeted) rows_[i].attempts = rows_[i].missed = rows_[i].silent = 1;
        busyUntilMs_ = nowMs + (dst == TARGET_ALL ? broadcastWaitMs() : unicastWaitMs(0));
        return true;
      }
      updateArmed(nowMs);
      ReceiverRow *r = nextToArm(nowMs);
      askedId_ = r ? r->id : 0;
      if (!r) return false;
      uint8_t via = routeFor(*r, r->silent);
      if (via) r->lastTriedVia = via;
      r->attempts++;
      r->missed++;
      r->silent++;
      out = make(Type::Arm, r->id, via);
      busyUntilMs_ = nowMs + unicastWaitMs(via);
      return true;
    }

    case Phase::Firing: {
      // Every copy, and its passed-on copy, must arrive before the release instant.
      uint32_t left = releaseAtMs_ - nowMs - 50;
      if (reached(nowMs, releaseAtMs_ - 50) || left < cfg_.air.fire) {
        phase_ = Phase::Collecting;
        firstSent_ = false;
        busyUntilMs_ = releaseAtMs_ + cfg_.pulseMs + broadcastWaitMs();
        return false;
      }
      uint8_t helper[MAX_HELPERS];
      int n = helpers(helper);
      bool passed = n && left >= 2 * cfg_.air.fireVia + 2 * proto::TURNAROUND_MS;
      out = make(Type::Fire, dst, passed ? helper[fireTurn_++ % n] : 0);
      uint32_t air = passed ? cfg_.air.fireVia : cfg_.air.fire;
      proto::FirePayload f{fireId_, (uint16_t)(releaseAtMs_ - (nowMs + air))};
      proto::put(out, f);
      busyUntilMs_ = nowMs + (passed ? firePairMs() : air + cfg_.fireGapMs);
      return true;
    }

    case Phase::Collecting:
      // Anyone without a FIRED gets asked for STATUS.
      if (retryNext(Type::Ping, nowMs, out)) return true;
      finishCollecting(nowMs);
      return false;

    case Phase::Disarming:
      {
        // Two copies to everyone, then one through each helper, for those who can't
        // hear us. They go straight after each other, before receiver 1's reply slot:
        // waiting for every reply first would take 12 s with 40 receivers.
        uint8_t helper[MAX_HELPERS];
        int copies = 2 + (dst == TARGET_ALL ? helpers(helper) : 0);
        if (disarmCopies_ < copies) {
          int i = disarmCopies_++;
          const ReceiverRow *one = dst == TARGET_ALL ? nullptr : find(dst);
          uint8_t via = one ? one->via : i < 2 ? 0 : helper[i - 2];
          out = make(Type::Disarm, dst, via);
          uint32_t sent = via ? 2 * cfg_.air.longestVia + proto::TURNAROUND_MS : cfg_.air.longest;
          if (one)
            busyUntilMs_ = nowMs + unicastWaitMs(via);
          else if (disarmCopies_ < copies)
            busyUntilMs_ = nowMs + sent + proto::TURNAROUND_MS;
          else
            busyUntilMs_ = nowMs + sent + broadcastWaitMs();
          return true;
        }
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
