// Heltec V4 hardware. The custom boards are in board_receiver.cpp and board_transmitter.cpp.
#include "board.h"

#if !defined(BOARD_SCOTCH_RECEIVER) && !defined(BOARD_SCOTCH_RECEIVER_SERVO) && !defined(BOARD_SCOTCH_TRANSMITTER)

#include <Arduino.h>
#include <driver/rtc_io.h>

namespace board {

namespace {
FemType g_fem = FemType::Unknown;

// Front-end gain in dB for SX1262 settings 1..22 dBm. Taken from Meshtastic's
// KCT8103L curve for the Heltec V4 R8 (the highest-gain V4 curve published), so
// the output estimate errs high and the cap stays safe. Replace with Heltec's
// measured V4.3.1 table or our own measurements when we have them.
constexpr int8_t kGain[22] = {13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13,
                              13, 13, 13, 12, 12, 11, 11, 10, 9,  8,  7};

int gainAt(int8_t setting) {
  if (setting < 1) return kGain[0];
  if (setting > 22) return kGain[21];
  return kGain[setting - 1];
}
}  // namespace

void init() {
  // Release any RTC holds left over from deep sleep before touching the pins.
  rtc_gpio_hold_dis((gpio_num_t)pins::FEM_POWER);
  rtc_gpio_hold_dis((gpio_num_t)pins::FEM_CSD);
  rtc_gpio_hold_dis((gpio_num_t)pins::FEM_CTX);

  pinMode(pins::LED, OUTPUT);
  digitalWrite(pins::LED, LOW);
  pinMode(pins::ADC_CTRL, OUTPUT);
  digitalWrite(pins::ADC_CTRL, LOW);
  pinMode(pins::VEXT_CTRL, OUTPUT);
  digitalWrite(pins::VEXT_CTRL, HIGH);  // OLED off until asked
  pinMode(pins::BUTTON_PRG, INPUT_PULLUP);
  analogReadResolution(12);
  // High-impedance divider: low attenuation (0 to ~1.0 V range), as Meshtastic does.
  analogSetPinAttenuation(pins::VBAT_ADC, ADC_2_5db);
}

FemType detectFem() {
  // Same method as Meshtastic: with the front-end rail on, CSD floats HIGH on
  // V4.3 (KCT8103L) and LOW on V4.2 (GC1109).
  pinMode(pins::FEM_POWER, OUTPUT);
  digitalWrite(pins::FEM_POWER, HIGH);
  delay(5);
  pinMode(pins::FEM_CSD, INPUT);
  delay(1);
  g_fem = digitalRead(pins::FEM_CSD) == HIGH ? FemType::KCT8103L : FemType::GC1109;

  pinMode(pins::FEM_CSD, OUTPUT);
  digitalWrite(pins::FEM_CSD, HIGH);
  pinMode(pins::FEM_CTX, OUTPUT);
  digitalWrite(pins::FEM_CTX, HIGH);  // start in bypass (lowest current)
  return g_fem;
}

const char *femName(FemType t) {
  switch (t) {
    case FemType::KCT8103L: return "KCT8103L (V4.3)";
    case FemType::GC1109: return "GC1109 (V4.2)";
    default: return "unknown";
  }
}

static void femPowerOn() {
  if (digitalRead(pins::FEM_POWER) != HIGH) {
    digitalWrite(pins::FEM_POWER, HIGH);
    delay(5);
  }
  digitalWrite(pins::FEM_CSD, HIGH);
}

void femRx(RxPath path) {
  femPowerOn();
  if (g_fem == FemType::KCT8103L) {
    digitalWrite(pins::FEM_CTX, path == RxPath::Bypass ? HIGH : LOW);
  }
  // GC1109 (V4.2): GPIO46 would select PA/bypass. Not supported here; this
  // project uses V4.3.1 boards only.
}

void femTx() {
  femPowerOn();
  if (g_fem == FemType::KCT8103L) digitalWrite(pins::FEM_CTX, HIGH);
}

void femOff() {
  digitalWrite(pins::FEM_CSD, LOW);
  digitalWrite(pins::FEM_POWER, LOW);
}

int estimatedOutputDbm(int8_t setting) { return setting + gainAt(setting); }

int8_t radioPowerFor(int dbmOut) {
  if (dbmOut > MAX_OUTPUT_DBM) dbmOut = MAX_OUTPUT_DBM;
  int8_t best = -9;  // SX1262 minimum
  for (int8_t s = -9; s <= 22; ++s) {
    if (estimatedOutputDbm(s) <= dbmOut) best = s;
  }
  return best;
}

void vext(bool on) { digitalWrite(pins::VEXT_CTRL, on ? LOW : HIGH); }
void led(bool on) { digitalWrite(pins::LED, on ? HIGH : LOW); }
bool buttonDown() { return digitalRead(pins::BUTTON_PRG) == LOW; }

uint16_t batteryMillivolts() {
  digitalWrite(pins::ADC_CTRL, HIGH);
  delay(10);
  uint32_t sum = 0;
  constexpr int kSamples = 16;
  for (int i = 0; i < kSamples; ++i) sum += analogReadMilliVolts(pins::VBAT_ADC);
  digitalWrite(pins::ADC_CTRL, LOW);
  return (uint16_t)((sum / kSamples) * pins::VBAT_DIVIDER);
}

}  // namespace board

#endif
