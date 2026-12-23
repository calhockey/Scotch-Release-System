#pragma once
// Scotch (receiver) state machine, free of hardware so it runs in native tests.
// The firmware feeds it decoded packets and the time, and carries out what it
// returns: send a reply at a given time, or pulse the release output.
//
// It also passes messages along for the transmitter, when a packet names it in
// `via`. Rules that keep that as safe as a direct message:
//   - It only repeats what it just received, once, and never a passed-on copy.
//     The copy keeps the transmitter's sequence number, so the receiver it is for
//     applies the same checks as to a direct packet, and acts on only one of them.
//   - Anything newer from the transmitter cancels a copy still waiting to go.
//   - Passing a message along changes nothing about its own state.
#include <stdint.h>

#include "packet.h"

namespace logic {

struct ReceiverConfig {
  uint8_t id = 1;                 // 1..254
  uint16_t kit = 0;
  // Armed lasts until DISARM, or until this long after the last ARM: the
  // transmitter is off, broken or out of range. It repeats ARM well inside this.
  // At most 255 s, because STATUS reports it in one byte.
  uint32_t lostContactMs = 120000;
  uint32_t maxCountdownMs = 10000;  // FIRE countdowns longer than this are refused
  uint32_t slotMs = 300;            // reply slot width (airtime + guard)
  proto::Airtimes air = {260, 260, 260, 260};
  uint8_t fwVersion = 1;
};

struct Reply {
  bool valid = false;
  proto::Packet packet;
  uint32_t sendAtMs = 0;
};

struct RxInfo {
  uint32_t endMs;       // time the packet finished arriving (RX-done interrupt)
  int16_t rssi;
  float snr;
  uint16_t batteryMv;
  bool charged;  // the release is ready to fire now (on the Heltec: always)
  uint8_t flags; // extra STATUS_FLAG_* to report

  RxInfo(uint32_t end, int16_t rssiDbm, float snrDb, uint16_t battery)
      : endMs(end), rssi(rssiDbm), snr(snrDb), batteryMv(battery), charged(true), flags(0) {}
};

class ReceiverLogic {
 public:
  ReceiverLogic(const ReceiverConfig &cfg, uint32_t lastSeq) : cfg_(cfg), replay_(lastSeq) {}

  // Feed every packet that decoded with this kit's key. Returns a reply to send.
  Reply onPacket(const proto::Packet &p, const RxInfo &rx);

  // Call on a queued reply just before sending it. A STATUS then says how things
  // are now, not when the request arrived: the capacitor usually finishes charging
  // while the receiver waits for its slot, which saves the transmitter asking again.
  void refresh(Reply &r, uint32_t nowMs, bool charged, uint8_t flags);

  // Ask whenever the radio is free, before sending a queued reply. True if there is
  // a copy to pass along: send it at once, because a FIRE countdown in it was
  // worked out for nowMs.
  bool nextPassOn(uint32_t nowMs, proto::Packet &out);

  // Call often. Returns true exactly once, at the release instant: pulse now.
  bool tick(uint32_t nowMs);

  // Call after the pulse; returns the FIRED reply.
  Reply fired(uint32_t nowMs, uint16_t batteryBeforeMv, uint16_t batteryMinMv);

  // The pin is still in after every try: back to HOLDING, so the transmitter shows
  // FAILED instead of FIRED. It can be armed and fired again.
  void releaseFailed();

  // The release can't fire (supply or pin): disarm. A release already counting down goes ahead.
  void supplyFault();

  // Long press on the local button or the servo's reset, once the release is re-set by hand.
  void localReset();

  proto::RxState state() const { return state_; }
  bool releaseScheduled() const { return scheduled_; }
  uint32_t lastSeq() const { return replay_.last(); }
  // True when lastSeq changed in a way that must be saved to flash.
  bool takePersistFlag() {
    bool f = persist_;
    persist_ = false;
    return f;
  }

 private:
  Reply status(const proto::Packet &req, const RxInfo &rx);
  uint32_t replyTime(const proto::Packet &req, uint32_t nowMs) const;
  uint32_t passedOnEndMs(const proto::Packet &req, uint32_t nowMs) const;
  void queuePassOn(const proto::Packet &p, uint32_t endMs);
  proto::RxState reportedState(bool charged) const;
  uint8_t armSecondsLeft(uint32_t nowMs) const;

  ReceiverConfig cfg_;
  proto::ReplayGuard replay_;
  proto::RxState state_ = proto::RxState::Holding;  // never anything else at boot
  uint32_t armUntilMs_ = 0;
  bool scheduled_ = false;
  uint32_t releaseAtMs_ = 0;
  uint32_t fireId_ = 0;       // fire command being counted down or last carried out
  bool firedOnce_ = false;
  uint16_t lastBefore_ = 0, lastMin_ = 0;
  bool passOn_ = false;       // passOnPacket_ is waiting to be sent
  proto::Packet passOnPacket_;
  uint32_t passOnRxEndMs_ = 0;
  uint8_t answerFrom_ = 0;    // whose reply to pass back, or 0, and to which command
  uint32_t answerSeq_ = 0;
  bool persist_ = false;
};

// True if time a is at or after time b, safe across millis() wrap.
inline bool reached(uint32_t now, uint32_t t) { return (int32_t)(now - t) >= 0; }

}  // namespace logic
