// Custom receiver board hardware (hardware/Receiver).
#include "board.h"

#if defined(BOARD_SCOTCH_RECEIVER)
#include <Arduino.h>

namespace board {

namespace {
uint32_t averageMillivolts(int pin, int samples) {
  uint32_t sum = 0;
  for (int i = 0; i < samples; ++i) sum += analogReadMilliVolts(pin);
  return sum / samples;
}

void output(int pin) {
  digitalWrite(pin, LOW);
  pinMode(pin, OUTPUT);
  digitalWrite(pin, LOW);
}
}  // namespace

void init() {
  // SOL_ARM, SOL_FIRE and the red LED belong to src/receiver/output.cpp.
  output(pins::LED_GREEN);
  output(pins::LORA_RXEN);
  pinMode(pins::LATCH_SW, INPUT);  // 3.3k pull-up on the board
  pinMode(pins::USB_DET, INPUT);
  pinMode(pins::BUTTON_PRG, INPUT_PULLUP);
  analogReadResolution(12);
}

// The E22 has no gain control for the ESP32 to set, only the RX switch.
FemType detectFem() { return FemType::E22; }
const char *femName(FemType t) { return t == FemType::E22 ? "E22-900M22S" : "unknown"; }
void femRx(RxPath) { digitalWrite(pins::LORA_RXEN, HIGH); }
void femTx() { digitalWrite(pins::LORA_RXEN, LOW); }
void femOff() { digitalWrite(pins::LORA_RXEN, LOW); }

int estimatedOutputDbm(int8_t setting) { return setting; }

int8_t radioPowerFor(int dbmOut) {
  if (dbmOut > 22) return 22;  // SX1262 and E22 maximum
  if (dbmOut < -9) return -9;
  return (int8_t)dbmOut;
}

void vext(bool) {}
void led(bool on) { digitalWrite(pins::LED_GREEN, on ? HIGH : LOW); }
void redLed(bool on) { digitalWrite(pins::LED_RED, on ? HIGH : LOW); }
bool buttonDown() { return digitalRead(pins::BUTTON_PRG) == LOW; }
bool latchClosed() { return digitalRead(pins::LATCH_SW) == LOW; }
uint16_t batteryMillivolts() { return (uint16_t)(averageMillivolts(pins::VBAT_ADC, 16) * pins::VBAT_DIVIDER); }
uint32_t capMillivolts() { return (uint32_t)(averageMillivolts(pins::CAP_ADC, 4) * pins::CAP_DIVIDER); }

}  // namespace board
#endif
