#pragma once
// Porterhouse (remote) logic, free of hardware so it runs in native tests.
//
// The firmware turns switch and button edges into armSwitch()/fireButton()
// calls, feeds decoded packets to onPacket(), and asks nextTx() whenever the
// radio is free. nextTx() returns at most one packet to send now.
#include <stdint.h>

#include "packet.h"
#include "receiver_logic.h"  // reached()

namespace logic {

// Receivers hang every 50 m, so 80 covers a 4 km line.
constexpr int MAX_RECEIVERS = 80;
constexpr uint8_t TARGET_ALL = proto::ADDR_ALL;

struct RemoteConfig {
  uint16_t kit = 0;
  uint8_t receiverIds[MAX_RECEIVERS] = {1, 2};
  int receiverCount = 2;
  uint32_t fireLeadMs = 3000;     // release instant this far after the FIRE button
  uint32_t fireGapMs = 100;       // gap between FIRE copies
  uint32_t airtimeMs = 260;       // airtime of the longest packet at current settings
  uint32_t slotMs = 300;          // must match the receivers
  uint32_t pulseMs = 200;         // receiver pulse length
  uint32_t renewMs = 10000;       // while armed, ask each receiver again this long after its last answer
  uint32_t renewWhileWaitingMs = 30000;  // the same while some haven't answered yet: ask those first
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
  bool supplyFault = false;  // its solenoid supply failed the last arm
  bool capLive = false;      // its solenoid capacitor is still charged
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
  uint16_t firedBatteryMinMv = 0;
};

// What to call this receiver on the screen: FAULT, the result of the current
// arm/fire round, LIVE (disarmed but its capacitor is still charged), or its state.
const char *rowWord(const ReceiverRow &r);

class RemoteLogic {
 public:
  RemoteLogic(const RemoteConfig &cfg, uint32_t firstSeq);

  // Target select (PRG button): ALL, then each receiver ID in turn. Idle only.
  void cycleTarget();
  uint8_t target() const { return target_; }

  // ARM switch moved. A switch found on at power-up must be seen off first.
  // On: ask every target until all have answered "armed" (Phase::Armed, the ARMED
  // light), then keep asking so the light stays true. There is no time limit.
  // Off: disarm, and ask again anyone who doesn't confirm it.
  void armSwitch(bool on, uint32_t nowMs);
  // FIRE button held long enough. Ignored unless fireAllowed().
  bool fireButton(uint32_t nowMs);
  bool fireAllowed(uint32_t nowMs) const;
  // Poll the target for STATUS (idle only).
  void ping(uint32_t nowMs);

  void onPacket(const proto::Packet &p, int16_t rssi, float snr, uint32_t nowMs);
  bool nextTx(uint32_t nowMs, proto::Packet &out);

  Phase phase() const { return phase_; }
  // Row indexes with the ones needing attention first (fault, failed, waiting,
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

 private:
  void startRound(Phase phase, uint32_t nowMs);
  proto::Packet make(proto::Type t, uint8_t dst);
  bool retryNext(proto::Type t, uint32_t nowMs, proto::Packet &out);
  // Answered "armed", and stays armed past a release started now.
  bool armedFor(const ReceiverRow &r, uint32_t nowMs) const;
  void updateArmed(uint32_t nowMs);
  ReceiverRow *nextToArm(uint32_t nowMs);
  void startDisarm(uint32_t nowMs);
  void finishCollecting(uint32_t nowMs);
  uint32_t broadcastWaitMs() const;
  uint32_t unicastWaitMs() const { return 2 * cfg_.airtimeMs + 250; }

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
  int disarmCopies_ = 0;
};

}  // namespace logic
