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

constexpr int MAX_RECEIVERS = 16;
constexpr uint8_t TARGET_ALL = proto::ADDR_ALL;

struct RemoteConfig {
  uint16_t kit = 0;
  uint8_t receiverIds[MAX_RECEIVERS] = {1, 2};
  int receiverCount = 2;
  uint32_t armWindowMs = 30000;   // must match the receivers
  uint32_t fireLeadMs = 3000;     // release instant this far after the FIRE button
  uint32_t fireGapMs = 100;       // gap between FIRE copies
  uint32_t airtimeMs = 260;       // airtime of the longest packet at current settings
  uint32_t slotMs = 300;          // must match the receivers
  uint32_t pulseMs = 200;         // receiver pulse length
  int maxAttempts = 5;
};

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
  void armSwitch(bool on, uint32_t nowMs);
  // FIRE button held long enough. Ignored unless fireAllowed().
  bool fireButton(uint32_t nowMs);
  bool fireAllowed(uint32_t nowMs) const;
  // Poll the target for STATUS (idle only).
  void ping(uint32_t nowMs);

  void onPacket(const proto::Packet &p, int16_t rssi, float snr, uint32_t nowMs);
  bool nextTx(uint32_t nowMs, proto::Packet &out);

  Phase phase() const { return phase_; }
  const ReceiverRow *rows() const { return rows_; }
  int rowCount() const { return cfg_.receiverCount; }
  ReceiverRow *row(uint8_t id);
  uint32_t lastSeq() const { return seq_; }
  uint32_t releaseAtMs() const { return releaseAtMs_; }
  uint32_t armExpiresMs() const { return armSentMs_ + cfg_.armWindowMs; }

 private:
  void startRound(Phase phase, uint32_t nowMs);
  proto::Packet make(proto::Type t, uint8_t dst);
  bool retryNext(proto::Type t, uint32_t nowMs, proto::Packet &out);
  void finishArming();
  void finishCollecting();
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
  uint32_t armSentMs_ = 0;
  uint32_t releaseAtMs_ = 0;
  uint32_t fireId_ = 0;
  uint32_t seq_;
  int disarmCopies_ = 0;
};

}  // namespace logic
