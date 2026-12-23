#pragma once
// The servo receiver board's release: a servo pulls a pin out of the strop's eye.
// Free of hardware so it runs in native tests. Call update() every few
// milliseconds, then drive the pins from the outputs.
//
// The rules (hardware/ReceiverServo/README.md):
//   - Nothing moves without fire() or goHome(). Power-up starts with everything off.
//   - A release goes straight to the release angle, and the arm stays there, also
//     between tries. A pin that springs back could catch a slack strop.
//   - "Worked" means that the pin is out. The board can't tell whether the box fell.
#include <stdint.h>

namespace logic {

// ---- Pin sensor ---------------------------------------------------------------

enum class PinPos : uint8_t { Unknown, NotSet, Home, Partly, Out };
const char *pinPosName(PinPos p);

// This unit's own sensor readings, stored when the box is set up. Magnets differ,
// and which way round the magnet sits decides which reading is higher.
struct PinLevels {
  static constexpr int MIN_SPAN_MV = 200;  // closer together than this: magnet missing or too far away
  uint16_t homeMv = 0;
  uint16_t outMv = 0;
  bool valid() const;
};

// Home: within 20 % of the way from the home reading. Out: at most 5 %
// short of the out reading, because the field barely changes over the last few
// millimetres, or up to 15 % past it, because the sensor drifts with temperature. A
// dead sensor must read neither.
PinPos classifyPin(uint32_t mv, const PinLevels &levels);

// ---- Servo --------------------------------------------------------------------

// Pulse widths for the two ends, 150 degrees apart.
struct ServoAngles {
  uint16_t homeUs = 667;
  uint16_t releaseUs = 2333;
  bool valid() const;  // both within 500 to 2500, and not nearly the same
};

class ServoRelease {
 public:
  enum class Fault : uint8_t { None, LowCell, PinNotSet, PinNotHome, NoPinReading, Supply };
  enum class Pulse : uint8_t { Off, Home, Release };
  enum class Result : uint8_t { None, PinOut, Failed };

  static constexpr uint16_t ARM_CELL_MV = 3600;    // a stalled servo on a cold cell needs this much
  static constexpr uint32_t SUPPLY_MIN_MV = 4700;  // 5.06 V expected
  static constexpr uint32_t SUPPLY_MAX_MV = 5400;
  static constexpr uint32_t SUPPLY_SETTLE_MS = 8;
  static constexpr uint32_t SUPPLY_LIMIT_MS = 50;
  static constexpr uint32_t PIN_WAIT_MS = 600;     // readings wait for the radio to stop sending
  static constexpr uint32_t PIN_PERIOD_MS = 1000;  // check it again this often while armed
  // One move, from its start. The first pulse starts at 5 ms and is over well
  // before the servo gets power, so the servo never sees part of a pulse.
  static constexpr uint32_t PULSE_AT_MS = 5;
  static constexpr uint32_t POWER_AT_MS = 15;
  static constexpr uint32_t MOVE_MS = 800;
  static constexpr uint32_t OFF_AT_MS = POWER_AT_MS + MOVE_MS;
  static constexpr uint32_t LOOK_AT_MS = OFF_AT_MS + 50;  // servo unpowered: the pin must stay out by itself
  static constexpr uint32_t LOOK_LIMIT_MS = LOOK_AT_MS + 50;
  static constexpr uint32_t REST_MS = 150;
  static constexpr int MAX_TRIES = 3;

  struct Inputs {
    uint32_t nowMs = 0;
    bool armed = false;
    uint16_t cellMv = 0;
    uint32_t supplyMv = 0;             // the 5 V boost
    bool limiting = false;             // the servo switch is limiting its current
    PinPos pin = PinPos::Unknown;      // a new reading if wantPin(), else Unknown
  };
  void update(const Inputs &in);

  // Release now. Goes ahead even if a check has failed since: the other receivers
  // are releasing at this instant.
  void fire() { fireAsked_ = true; }
  // Drive the arm home, for a person holding the pin out with the knob. False
  // (and nothing moves) while armed or moving.
  bool goHome();
  void look() { lookAsked_ = true; }  // read the pin once, to report it

  // Outputs. Turn them on in this order, and off in reverse.
  bool holdOn() const { return hold_; }    // PWR_HOLD
  bool boostOn() const { return boost_; }  // SRV_ARM
  Pulse pulse() const { return pulse_; }   // SRV_PWM
  bool powerOn() const { return power_; }  // SRV_FIRE
  bool wantPin() const { return wantPin_; }

  bool ready() const { return stage_ == Stage::Ready; }  // armed and checked: FIRE may be accepted
  bool moving() const { return fireAsked_ || stage_ == Stage::Moving; }
  Result result() const { return result_; }  // of the last fire()
  int tries() const { return tries_; }
  bool limited() const { return limited_; }  // the current limit cut in during the last release
  PinPos pin() const { return pin_; }        // last known
  Fault fault() const { return fault_; }     // held until disarmed

  // Why the transmitter can't have it armed. Held until it arms, or for the pin
  // until the pin reads home.
  bool supplyBad() const { return supplyBad_; }
  bool cellLow() const { return cellLow_; }
  bool pinBlocksArming() const;

 private:
  enum class Stage : uint8_t { Off, Checking, Ready, Faulted, Moving };
  void allOff();
  void startMove(bool home, uint32_t nowMs);
  void updateMove(const Inputs &in);
  void updateChecks(const Inputs &in);
  void fail(Fault f);
  bool pinOk(PinPos p) const { return p == PinPos::Home || (retryAllowed_ && p != PinPos::NotSet); }

  Stage stage_ = Stage::Off;
  uint32_t sinceMs_ = 0;
  uint32_t pinSinceMs_ = 0;
  bool fireAsked_ = false, homeAsked_ = false, lookAsked_ = false, wantPin_ = false;
  bool hold_ = false, boost_ = false, power_ = false;
  Pulse pulse_ = Pulse::Off;
  bool goingHome_ = false;
  bool resting_ = false;       // between two tries
  bool supplyOk_ = false, pinSeen_ = false;
  bool retryAllowed_ = false;  // the last release failed: the arm is no longer home, but trying again is right
  bool supplyBad_ = false, cellLow_ = false, limited_ = false;
  int tries_ = 0;
  Result result_ = Result::None;
  Fault fault_ = Fault::None;
  PinPos pin_ = PinPos::Unknown;
};
const char *servoFaultName(ServoRelease::Fault f);

// ---- Asking for the arm to go home ----------------------------------------------

// Plug a USB cable in twice within 5 s. The board has no button fitted, and this
// can't happen at power-up or by charging as normal. The caller also checks that
// the box is not armed and that its pin is not home.
class UsbTwice {
 public:
  static constexpr uint32_t WINDOW_MS = 5000;
  static constexpr uint32_t STEADY_MS = 100;  // contacts bounce
  bool update(bool usb, uint32_t nowMs);      // true once, at the second plug-in

 private:
  bool started_ = false, raw_ = false, steady_ = false, once_ = false;
  uint32_t rawSinceMs_ = 0, firstMs_ = 0;
};

}  // namespace logic
