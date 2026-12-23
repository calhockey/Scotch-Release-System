#pragma once
// Porterhouse (remote) logic, free of hardware so it runs in native tests.
//
// The firmware turns switch and button edges into armSwitch()/fireButton()
// calls, feeds decoded packets to onPacket(), and asks nextTx() whenever the
// radio is free. nextTx() returns at most one packet to send now.
//
// Every receiver is asked direct first. One that doesn't answer is asked again
// through a neighbour that does (Packet::via), and that route is kept until ARM
// goes off. FIRE is always sent direct to everyone; when some receivers need a
// neighbour, each copy also names one to repeat it.
#include <stdint.h>

#include "packet.h"
#include "receiver_logic.h"  // reached()

namespace logic {

// Receivers hang every 50 m, so 80 covers a 4 km line.
constexpr int MAX_RECEIVERS = 80;
constexpr uint8_t TARGET_ALL = proto::ADDR_ALL;
// Receivers passing messages along at once. Each needs FIRE_PASSES turns in the
// FIRE countdown, so more would mean a longer wait after the button.
constexpr int MAX_HELPERS = 4;
constexpr int FIRE_PASSES = 4;

struct RemoteConfig {
  uint16_t kit = 0;
  uint8_t receiverIds[MAX_RECEIVERS] = {1, 2};
  int receiverCount = 2;
  uint32_t fireLeadMs = 3000;     // release instant this far after the FIRE button (longer with helpers)
  uint32_t maxFireLeadMs = 9500;  // receivers refuse a countdown over 10 s
  uint32_t fireGapMs = 100;       // gap between FIRE copies
  proto::Airtimes air = {260, 260, 260, 260};  // at the current radio settings
  uint32_t slotMs = 300;          // must match the receivers
  uint32_t pulseMs = 950;         // from the release until a receiver knows it worked; the servo is the slowest
  uint32_t renewMs = 10000;       // while armed, ask each receiver again this long after its last answer
  uint32_t renewWhileWaitingMs = 30000;  // the same while some haven't answered yet: ask those first
  int directTries = 3;            // unanswered in a row before trying another way (maxAttempts for one that has answered direct)
  int maxAttempts = 5;            // unanswered in a row before a receiver shows FAILED
};

// For a static_assert on the kit's ID list: 1 to MAX_RECEIVERS IDs, each from 1 to
// MAX_RECEIVERS (the ID sets the reply slot, so a high ID makes every round slow),
// none twice. Recursive because the ESP32 build is C++11.
constexpr bool idInList(const uint8_t *ids, int n, uint8_t id) {
  return n > 0 && (ids[0] == id || idInList(ids + 1, n - 1, id));
}
constexpr bool idsAreUnique(const uint8_t *ids, int n) {
  return n <= 0 || (ids[0] >= 1 && ids[0] <= MAX_RECEIVERS && !idInList(ids + 1, n - 1, ids[0]) &&
                    idsAreUnique(ids + 1, n - 1));
}
constexpr bool validIds(const uint8_t *ids, int n) { return n >= 1 && n <= MAX_RECEIVERS && idsAreUnique(ids, n); }

enum class Phase : uint8_t { Idle, Arming, Armed, Firing, Collecting, Done, Disarming };
const char *phaseName(Phase p);

enum class Result : uint8_t { None, Pending, Armed, Fired, Failed };
const char *resultName(Result r);

struct ReceiverRow {
  uint8_t id = 0;
  bool heard = false;
  proto::RxState state = proto::RxState::Holding;
  uint16_t batteryMv = 0;
  bool lowBattery = false;
  bool supplyFault = false;  // its solenoid or servo supply failed the last arm
  bool capLive = false;      // its solenoid capacitor is still charged
  bool pinNotHome = false;   // servo receiver: won't arm until its pin is home
  int8_t rssiUp = 0;       // what the receiver heard from us
  float snrUp = 0;
  int16_t rssiDown = 0;    // what we heard from the receiver
  float snrDown = 0;
  uint32_t lastHeardMs = 0;
  Result result = Result::None;
  int attempts = 0;
  int missed = 0;                 // asked this many times since it last did what was asked
  uint32_t confirmedMs = 0;       // when it last answered "armed"
  uint32_t armedUntilMs = 0;      // when it disarms itself if it hears nothing more
  bool targeted = false;
  uint8_t via = 0;                // the receiver that passes messages to this one, or 0: direct
  uint8_t lastTriedVia = 0;       // the last one asked to pass ARM along, answered or not
  int silent = 0;                 // asked this many times since it last answered at all
  int neighbourTries = 0;         // asks since the direct tries ran out
  bool heardDirect = false;       // answered direct at least once in this round
  bool answersDirect = false;     // and still does, so it can pass messages along for others
  uint32_t lastReplySeq = 0;      // older replies than this are ignored
  uint16_t firedBatteryMinMv = 0;
};

// What to call this receiver on the screen: FAULT, FIX PIN, the result of the current
// arm/fire round, LIVE (disarmed but its capacitor is still charged), or its state.
const char *rowWord(const ReceiverRow &r);

class RemoteLogic {
 public:
  RemoteLogic(const RemoteConfig &cfg, uint32_t firstSeq);

  // Target select (PRG button): ALL, then each receiver ID in turn. Idle only.
  void cycleTarget();
  void targetAll();
  uint8_t target() const { return target_; }

  // ARM switch moved. A switch found on at power-up must be seen off first.
  // On: ask every target until all have answered "armed" (Phase::Armed, the ARMED
  // light), through a neighbour where needed, then keep asking so the light stays true. There is no time limit.
  // Off: disarm, and ask again anyone who doesn't confirm it.
  void armSwitch(bool on, uint32_t nowMs);
  // FIRE button held long enough. Ignored unless fireAllowed().
  bool fireButton(uint32_t nowMs);
  bool fireAllowed(uint32_t nowMs) const;
  // Poll the target for STATUS (idle only).
  void ping(uint32_t nowMs);

  void onPacket(const proto::Packet &p, int16_t rssi, float snr, uint32_t nowMs);
  bool nextTx(uint32_t nowMs, proto::Packet &out);

  // True when nothing is on the air and no reply is expected, so the transmitter
  // board may refresh its screen (whose supply is noisy and next to the radio) before
  // the next nextTx(). Also true just before the release: the first FIRED reply comes
  // a pulse and a reply slot after it. Never while the FIRE copies are going out.
  bool radioGap(uint32_t nowMs) const;

  Phase phase() const { return phase_; }
  // Row indexes with the ones needing attention first (fault, pin, failed, waiting,
  // live capacitor, not heard, low battery), for a screen too small for them all.
  // Fills at most cap; returns how many.
  int attentionOrder(int *out, int cap) const;
  int countState(proto::RxState s) const;
  int countResult(Result r) const;
  int countTargeted() const;

  const ReceiverRow *rows() const { return rows_; }
  int rowCount() const { return cfg_.receiverCount; }
  ReceiverRow *row(uint8_t id);
  uint32_t lastSeq() const { return seq_; }
  uint32_t releaseAtMs() const { return releaseAtMs_; }
  // How far ahead of the button the release would be: longer when messages have to
  // be passed along, so that each helper gets FIRE_PASSES turns.
  uint32_t fireLeadMs() const;
  // How many receivers may pass messages along: fewer at slow radio settings, where
  // their copies of FIRE don't fit in the countdown. 0: none can.
  int maxHelpers() const;

 private:
  void startRound(Phase phase, uint32_t nowMs);
  proto::Packet make(proto::Type t, uint8_t dst, uint8_t via = 0);
  const ReceiverRow *find(uint8_t id) const;
  int helpers(uint8_t *out) const;          // the receivers passing messages along now
  uint8_t neighbourFor(const ReceiverRow &r, int n) const;
  uint8_t routeFor(ReceiverRow &r, int unanswered);
  uint32_t firePairMs() const;              // a FIRE copy and its passed-on copy
  bool retryNext(proto::Type t, uint32_t nowMs, proto::Packet &out);
  // Answered "armed", and stays armed past a release started now.
  bool armedFor(const ReceiverRow &r, uint32_t nowMs, uint32_t leadMs) const;
  void updateArmed(uint32_t nowMs);
  ReceiverRow *nextToArm(uint32_t nowMs);
  void startDisarm(uint32_t nowMs);
  void finishCollecting(uint32_t nowMs);
  uint32_t broadcastWaitMs() const;
  uint32_t unicastWaitMs(uint8_t via) const {
    return via ? 4 * cfg_.air.longestVia + 3 * proto::TURNAROUND_MS + 250 : 2 * cfg_.air.longest + 250;
  }

  RemoteConfig cfg_;
  ReceiverRow rows_[MAX_RECEIVERS];
  uint8_t target_ = TARGET_ALL;
  Phase phase_ = Phase::Idle;
  bool armSwitchOn_ = false;
  bool armSwitchSeenOff_ = false;
  bool firstSent_ = false;
  bool pingPending_ = false;
  uint32_t busyUntilMs_ = 0;
  uint8_t askedId_ = 0;       // the one receiver we are waiting for, or 0
  int armCursor_ = 0;
  bool renewTurn_ = false;
  uint32_t releaseAtMs_ = 0;
  uint32_t fireId_ = 0;
  uint32_t seq_;
  uint32_t roundSeq_;         // replies to anything up to here are out of date
  int fireTurn_ = 0;
  int disarmCopies_ = 0;
};

}  // namespace logic
