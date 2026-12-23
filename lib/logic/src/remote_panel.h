#pragma once
// What the custom transmitter board's operator sees and presses: the words on the
// e-paper, when to refresh it, the lights, the FIRE button and the flat-battery
// cutoff. Free of hardware so it runs in native tests.
#include <stdint.h>

#include "remote_logic.h"

namespace logic {

// ---- FIRE button ------------------------------------------------------------

// ARM on: hold FIRE to release. ARM off: a tap picks the next target and a hold goes
// back to ALL, because the board's other button is inside the case. A press only
// counts if ARM stays as it was for the whole press.
class FireControl {
 public:
  enum class Event : uint8_t { None, Fire, NextTarget, TargetAll };
  static constexpr uint32_t HOLD_MS = 1000;
  // Every loop, with debounced inputs.
  Event update(bool pressed, bool armOn, uint32_t nowMs);

 private:
  bool down_ = false;
  bool armOn_ = false;
  bool spent_ = false;
  uint32_t sinceMs_ = 0;
};

// ---- Lights -----------------------------------------------------------------

struct Lights {
  bool red;
  bool green;
};
// Red steady: every target has confirmed, FIRE works. Red flashing: releasing.
// Green flashing: working on it (arming, checking, disarming). A green blip every
// 5 s: on, and safe.
Lights panelLights(const RemoteLogic &remote, uint32_t nowMs);

// ---- Screen -----------------------------------------------------------------

struct PanelInfo {
  uint16_t batteryMv = 0;
  bool lowBattery = false;
  bool usb = false;
  bool armSwitchOn = false;
  int radioError = 0;  // from starting the radio, 0 = fine
};

struct ScreenText {
  static constexpr int ROWS = 7;
  struct Row {
    char main[14];    // "S12 FAILED"
    char detail[20];  // "3.71V -112" or "3.71V via S11"
  };
  bool live;          // white on black: receivers may be armed
  char head[14];      // "ARMED"
  char target[20];    // "ALL 19 receivers"
  char battery[10];   // this transmitter's own
  char hint[30];      // what to do next, or how far it has got
  int rowCount;
  Row rows[ROWS];
};
void buildScreen(const RemoteLogic &remote, const PanelInfo &info, uint32_t nowMs, ScreenText &out);
void buildFlatBatteryScreen(uint16_t batteryMv, ScreenText &out);

enum class Refresh : uint8_t { None, Partial, Full };  // about 0.3 s, about 2 s and it flashes

// Decides when to refresh. The maker asks for a full refresh after 5 partial ones,
// and for 3 minutes between updates (good-display.com/news/80.html). So signal and
// battery numbers wait for the 3 minutes, and only what the operator must see is
// shown at once.
class ScreenScheduler {
 public:
  static constexpr uint32_t MIN_GAP_MS = 4000;  // between refreshes, unless the headline changes
  static constexpr uint32_t DETAIL_MS = 180000;
  static constexpr int PARTIALS_BEFORE_FULL = 5;
  static constexpr uint32_t SETTLED_MS = 10000;  // the full one waits until the operator has stopped
  static constexpr uint32_t DAY_MS = 24UL * 3600 * 1000;

  // `radioGap` is RemoteLogic::radioGap(). `fireDown`: the button is pressed, so a
  // release may be about to start.
  Refresh next(const ScreenText &want, Phase phase, bool radioGap, bool fireDown, uint32_t nowMs) const;
  // The refresh next() asked for has started.
  void started(Refresh kind, const ScreenText &shown, uint32_t nowMs);
  // The screen didn't answer. Try again with a full refresh, but only when idle: a
  // broken screen must not keep holding up the radio.
  void failed(uint32_t nowMs);

 private:
  ScreenText shown_ = {};
  bool valid_ = false;  // shown_ is on the screen
  bool failed_ = false;
  int partials_ = 0;
  uint32_t lastMs_ = 0;
  uint32_t lastFullMs_ = 0;
};

// ---- Flat battery -----------------------------------------------------------

// A LiPo is damaged below about 3 V, and the board itself runs on below that.
class BatteryCutoff {
 public:
  static constexpr uint16_t CUTOFF_MV = 3250;
  static constexpr int READINGS = 3;  // in a row, so that one dip doesn't count
  // On each battery reading. True: switch off. Never while a receiver may be armed.
  bool update(uint16_t batteryMv, bool usb, bool armSwitchOn, Phase phase);

 private:
  int low_ = 0;
};

}  // namespace logic
