#pragma once
// The receiver board's 20 V solenoid supply (SOL_ARM, CAP_ADC), free of
// hardware so it runs in native tests. Call update() every few milliseconds
// with the capacitor voltage, then drive SOL_ARM from boostOn().
#include <stdint.h>

namespace logic {

class SolenoidSupply {
 public:
  enum class Fault : uint8_t { None, NoCharge, OverVoltage };

  static constexpr uint32_t READY_MV = 17600;       // lowest voltage planned for firing
  static constexpr uint32_t TOP_UP_MV = 18200;      // boost back on below this
  static constexpr uint32_t MAX_MV = 23000;         // the capacitor is rated 25 V
  static constexpr uint32_t EMPTY_MV = 1500;        // too little left to move the coil
  static constexpr uint32_t CHARGE_LIMIT_MS = 1000; // normal is about 0.4 s
  static constexpr uint32_t TOP_UP_MS = 200;        // boost run past READY_MV before it pauses

  void update(bool armed, uint32_t capMv, uint32_t nowMs);

  bool boostOn() const { return boost_; }
  bool ready() const { return ready_; }  // armed, charged and no fault: FIRE may be accepted
  bool empty() const { return empty_; }  // disarmed and drained
  Fault fault() const { return fault_; } // held until disarmed

 private:
  void fail(Fault f);

  bool charging_ = false;  // armed and started
  uint32_t boostSinceMs_ = 0;
  uint32_t readySinceMs_ = 0;
  bool boost_ = false;
  bool ready_ = false;
  bool empty_ = false;
  Fault fault_ = Fault::None;
};

const char *supplyFaultName(SolenoidSupply::Fault f);

}  // namespace logic
