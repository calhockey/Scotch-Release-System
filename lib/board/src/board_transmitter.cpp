// Custom transmitter board hardware (hardware/Scotch).
#include "board.h"

#if defined(BOARD_SCOTCH_TRANSMITTER)
#include <Arduino.h>
#include <driver/rtc_io.h>
#include <esp_sleep.h>

namespace board {

namespace {
void output(int pin, int level) {
  digitalWrite(pin, level);
  pinMode(pin, OUTPUT);
  digitalWrite(pin, level);
}

// Held through deep sleep, so that the sleeping radio and screen neither wake up
// nor see a floating input.
struct Held {
  int pin;
  int level;
};
constexpr Held HELD[] = {{pins::LORA_NSS, HIGH}, {pins::LORA_RST, HIGH}, {pins::LORA_RXEN, LOW},
                         {pins::LORA_SCK, LOW},  {pins::LORA_MOSI, LOW}, {pins::EPD_CS, HIGH},
                         {pins::EPD_DC, LOW},    {pins::EPD_RST, HIGH}};
}  // namespace

void init() {
  for (const Held &h : HELD) rtc_gpio_hold_dis((gpio_num_t)h.pin);
  output(pins::LED_GREEN, LOW);
  output(pins::LED_RED, LOW);
  output(pins::LORA_RXEN, LOW);
  output(pins::LORA_NSS, HIGH);
  output(pins::EPD_CS, HIGH);
  output(pins::EPD_DC, LOW);
  output(pins::EPD_RST, HIGH);
  // Pulled down so that a screen that isn't plugged in reads "not busy".
  pinMode(pins::EPD_BUSY, INPUT_PULLDOWN);
  pinMode(pins::ARM_SWITCH, INPUT);  // 10k pull-ups on the board
  pinMode(pins::FIRE_BUTTON, INPUT);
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
bool usbPresent() { return digitalRead(pins::USB_DET) == HIGH; }

uint16_t batteryMillivolts() {
  constexpr int kSamples = 16;
  uint32_t sum = 0;
  for (int i = 0; i < kSamples; ++i) sum += analogReadMilliVolts(pins::VBAT_ADC);
  return (uint16_t)((sum / kSamples) * pins::VBAT_DIVIDER);
}

void sleepUntilUsb() {
  led(false);
  redLed(false);
  for (const Held &h : HELD) {
    output(h.pin, h.level);  // also takes SCK and MOSI back from the SPI peripheral
    rtc_gpio_hold_en((gpio_num_t)h.pin);
  }
  esp_sleep_enable_ext0_wakeup((gpio_num_t)pins::USB_DET, 1);
  esp_deep_sleep_start();
  for (;;) {
  }
}

}  // namespace board
#endif
