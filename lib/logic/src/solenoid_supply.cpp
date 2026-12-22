#include "solenoid_supply.h"

namespace logic {

void SolenoidSupply::fail(Fault f) {
  fault_ = f;
  boost_ = false;
  ready_ = false;
}

void SolenoidSupply::update(bool armed, uint32_t capMv, uint32_t nowMs) {
  empty_ = !armed && capMv < EMPTY_MV;
  if (!armed) {
    charging_ = boost_ = ready_ = false;
    fault_ = Fault::None;
    return;
  }
  if (fault_ != Fault::None) return;
  if (capMv > MAX_MV) return fail(Fault::OverVoltage);

  bool wasReady = ready_;
  ready_ = capMv >= READY_MV;
  if (!charging_ || (!boost_ && capMv < TOP_UP_MV)) {
    charging_ = boost_ = true;
    boostSinceMs_ = readySinceMs_ = nowMs;
    return;
  }
  if (!boost_) return;
  if (!ready_) {
    if (nowMs - boostSinceMs_ >= CHARGE_LIMIT_MS) fail(Fault::NoCharge);
    return;
  }
  if (!wasReady) readySinceMs_ = nowMs;
  if (nowMs - readySinceMs_ >= TOP_UP_MS) boost_ = false;  // quiet for the radio until it sags
}

const char *supplyFaultName(SolenoidSupply::Fault f) {
  switch (f) {
    case SolenoidSupply::Fault::None: return "none";
    case SolenoidSupply::Fault::NoCharge: return "did not reach 17.6 V in 1 s";
    case SolenoidSupply::Fault::OverVoltage: return "above 23 V";
  }
  return "?";
}

}  // namespace logic
