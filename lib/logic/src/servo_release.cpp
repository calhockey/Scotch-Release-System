#include "servo_release.h"

namespace logic {

const char *pinPosName(PinPos p) {
  switch (p) {
    case PinPos::Unknown: return "not read yet";
    case PinPos::NotSet: return "sensor not set up";
    case PinPos::Home: return "home";
    case PinPos::Partly: return "partly out";
    case PinPos::Out: return "out";
  }
  return "?";
}

static int distance(int a, int b) { return a > b ? a - b : b - a; }

bool PinLevels::valid() const { return homeMv && outMv && distance(homeMv, outMv) >= MIN_SPAN_MV; }

PinPos classifyPin(uint32_t mv, const PinLevels &levels) {
  if (!levels.valid()) return PinPos::NotSet;
  int span = distance(levels.homeMv, levels.outMv);
  if (distance((int)mv, levels.homeMv) * 5 <= span) return PinPos::Home;
  // How far short of the out reading, towards home. Negative: past it.
  int shortBy = levels.homeMv > levels.outMv ? (int)mv - levels.outMv : levels.outMv - (int)mv;
  if (shortBy * 20 <= span && -shortBy * 100 <= span * 15) return PinPos::Out;
  return PinPos::Partly;
}

bool ServoAngles::valid() const {
  auto ok = [](uint16_t us) { return us >= 500 && us <= 2500; };
  return ok(homeUs) && ok(releaseUs) && distance(homeUs, releaseUs) >= 500;
}

const char *servoFaultName(ServoRelease::Fault f) {
  switch (f) {
    case ServoRelease::Fault::None: return "none";
    case ServoRelease::Fault::LowCell: return "battery under 3.6 V";
    case ServoRelease::Fault::PinNotSet: return "pin sensor not set up (console: pin home, pin out)";
    case ServoRelease::Fault::PinNotHome: return "pin not home";
    case ServoRelease::Fault::NoPinReading: return "no pin reading";
    case ServoRelease::Fault::Supply: return "servo supply not at 5 V";
  }
  return "?";
}

bool ServoRelease::pinBlocksArming() const { return pin_ != PinPos::Unknown && !pinOk(pin_); }

void ServoRelease::allOff() {
  power_ = false;
  pulse_ = Pulse::Off;
  boost_ = false;
  hold_ = false;
  wantPin_ = false;
}

void ServoRelease::fail(Fault f) {
  allOff();
  fault_ = f;
  stage_ = Stage::Faulted;
}

bool ServoRelease::goHome() {
  if (moving() || stage_ != Stage::Off) return false;
  homeAsked_ = true;
  return true;
}

void ServoRelease::startMove(bool home, uint32_t nowMs) {
  allOff();
  goingHome_ = home;
  resting_ = false;
  stage_ = Stage::Moving;
  sinceMs_ = nowMs;
}

void ServoRelease::update(const Inputs &in) {
  if (in.pin != PinPos::Unknown) pin_ = in.pin;

  if (fireAsked_) {
    fireAsked_ = homeAsked_ = false;
    fault_ = Fault::None;
    result_ = Result::None;
    limited_ = false;
    tries_ = 1;
    startMove(false, in.nowMs);
  } else if (homeAsked_) {
    homeAsked_ = false;
    startMove(true, in.nowMs);
  }
  if (stage_ == Stage::Moving) return updateMove(in);

  if (!in.armed) {
    if (stage_ != Stage::Off) allOff();
    stage_ = Stage::Off;
    fault_ = Fault::None;
    if (in.pin != PinPos::Unknown) lookAsked_ = false;
    wantPin_ = lookAsked_;
    return;
  }
  lookAsked_ = false;
  updateChecks(in);
}

void ServoRelease::updateMove(const Inputs &in) {
  if (resting_) {
    if (in.nowMs - sinceMs_ < REST_MS) return;
    resting_ = false;
    ++tries_;
    sinceMs_ = in.nowMs;
  }
  uint32_t t = in.nowMs - sinceMs_;
  hold_ = true;
  boost_ = t < OFF_AT_MS;
  pulse_ = t < PULSE_AT_MS || t >= OFF_AT_MS ? Pulse::Off : goingHome_ ? Pulse::Home : Pulse::Release;
  power_ = t >= POWER_AT_MS && t < OFF_AT_MS;
  if (!goingHome_ && power_ && in.limiting) limited_ = true;
  if (t < LOOK_AT_MS) return;

  if (goingHome_) {
    retryAllowed_ = false;
    pin_ = PinPos::Unknown;  // the person still has to let the pin back in
    allOff();
    stage_ = Stage::Off;
    return;
  }
  bool seen = wantPin_ && in.pin != PinPos::Unknown;
  bool out = seen && in.pin == PinPos::Out;
  if (!seen && t < LOOK_LIMIT_MS) {
    wantPin_ = true;
    return;
  }
  if (!out && tries_ < MAX_TRIES) {
    wantPin_ = false;
    resting_ = true;
    sinceMs_ = in.nowMs;
    return;
  }
  result_ = out ? Result::PinOut : Result::Failed;
  retryAllowed_ = !out;
  allOff();
  stage_ = Stage::Off;
}

void ServoRelease::updateChecks(const Inputs &in) {
  uint32_t t = in.nowMs - sinceMs_;
  switch (stage_) {
    case Stage::Off:
      supplyBad_ = cellLow_ = false;
      if (in.cellMv < ARM_CELL_MV) {
        cellLow_ = true;
        return fail(Fault::LowCell);
      }
      stage_ = Stage::Checking;
      sinceMs_ = in.nowMs;
      supplyOk_ = pinSeen_ = false;
      boost_ = wantPin_ = true;
      return;

    case Stage::Checking:
      if (!pinSeen_ && in.pin != PinPos::Unknown) {
        if (!pinOk(in.pin)) return fail(in.pin == PinPos::NotSet ? Fault::PinNotSet : Fault::PinNotHome);
        pinSeen_ = true;
        wantPin_ = false;
      }
      if (!supplyOk_ && t >= SUPPLY_SETTLE_MS) {
        supplyOk_ = in.supplyMv >= SUPPLY_MIN_MV && in.supplyMv <= SUPPLY_MAX_MV;
        if (supplyOk_) {
          boost_ = false;  // quiet for the radio
        } else if (t >= SUPPLY_LIMIT_MS) {
          supplyBad_ = true;
          return fail(Fault::Supply);
        }
      }
      if (!pinSeen_ && t >= PIN_WAIT_MS) return fail(Fault::NoPinReading);
      if (supplyOk_ && pinSeen_) {
        stage_ = Stage::Ready;
        pinSinceMs_ = in.nowMs;
      }
      return;

    case Stage::Ready:
      if (in.pin != PinPos::Unknown) {
        if (!pinOk(in.pin)) return fail(Fault::PinNotHome);
        pinSinceMs_ = in.nowMs;
      }
      wantPin_ = in.nowMs - pinSinceMs_ >= PIN_PERIOD_MS;
      return;

    case Stage::Faulted:
    case Stage::Moving: return;
  }
}

bool UsbTwice::update(bool usb, uint32_t nowMs) {
  if (!started_) {
    started_ = true;
    raw_ = steady_ = usb;
    rawSinceMs_ = nowMs;
    return false;
  }
  if (usb != raw_) {
    raw_ = usb;
    rawSinceMs_ = nowMs;
  }
  if (raw_ == steady_ || nowMs - rawSinceMs_ < STEADY_MS) return false;
  steady_ = raw_;
  if (!steady_) return false;
  bool second = once_ && nowMs - firstMs_ <= WINDOW_MS;
  once_ = !second;
  firstMs_ = nowMs;
  return second;
}

}  // namespace logic
