#include "epaper_panel.h"

#if defined(BOARD_SCOTCH_TRANSMITTER)
#include <Arduino.h>

#include "board.h"
#include "epaper_draw.h"

namespace epaper {

namespace {
// The SSD1681 takes up to 20 MHz. 4 MHz sends both images in about 20 ms.
const SPISettings SPI_SETTINGS(4000000, MSBFIRST, SPI_MODE0);

// Typical times at 25 C are 2 s and 0.3 s (GDEM0154D67WT spec, 6.2). Slower when cold.
constexpr uint32_t FULL_TIMEOUT_MS = 12000;
constexpr uint32_t PARTIAL_TIMEOUT_MS = 3000;
// "Finished" sooner than this means that nothing is plugged in (BUSY has a pull-down).
constexpr uint32_t SHORTEST_MS = 50;

// SSD1681 commands, from its datasheet's command table
constexpr uint8_t DRIVER_OUTPUT = 0x01, DEEP_SLEEP = 0x10, DATA_ENTRY = 0x11, SW_RESET = 0x12, TEMP_SENSOR = 0x18,
                  ACTIVATE = 0x20, UPDATE_CONTROL = 0x22, WRITE_NEW = 0x24, WRITE_OLD = 0x26, BORDER = 0x3C,
                  X_RANGE = 0x44, Y_RANGE = 0x45, X_START = 0x4E, Y_START = 0x4F;
// Power up, read the temperature, load its waveform, refresh, power down again.
constexpr uint8_t RUN_FULL = 0xF7, RUN_PARTIAL = 0xFF;
}  // namespace

void Panel::command(uint8_t c, const uint8_t *data, size_t n) {
  spi_.beginTransaction(SPI_SETTINGS);
  digitalWrite(pins::EPD_DC, LOW);
  digitalWrite(pins::EPD_CS, LOW);
  spi_.write(c);
  if (n) {
    digitalWrite(pins::EPD_DC, HIGH);
    spi_.writeBytes(data, n);
  }
  digitalWrite(pins::EPD_CS, HIGH);
  spi_.endTransaction();
}

bool Panel::waitReady(uint32_t timeoutMs) {
  uint32_t t0 = millis();
  while (digitalRead(pins::EPD_BUSY) == HIGH) {
    if (millis() - t0 > timeoutMs) return false;
    delay(1);
  }
  return true;
}

void Panel::window() {
  const uint8_t entry[] = {0x03}, x[] = {0, SIZE / 8 - 1}, y[] = {0, 0, SIZE - 1, 0}, zero[] = {0, 0};
  command(DATA_ENTRY, entry, 1);
  command(X_RANGE, x, 2);
  command(Y_RANGE, y, 4);
  command(X_START, zero, 1);
  command(Y_START, zero, 2);
}

bool Panel::start(const uint8_t *before, const uint8_t *image, bool full) {
  // The panel sleeps between refreshes, and only a reset wakes it.
  digitalWrite(pins::EPD_RST, LOW);
  delay(1);
  digitalWrite(pins::EPD_RST, HIGH);
  delay(1);
  if (!waitReady(100)) return false;
  command(SW_RESET);
  delay(1);
  if (!waitReady(100)) return false;

  const uint8_t lines[] = {SIZE - 1, 0, 0}, internalSensor[] = {0x80};
  // The border follows the image's white on a full refresh and is left alone on a partial one.
  const uint8_t border[] = {(uint8_t)(full ? 0x05 : 0x80)}, run[] = {full ? RUN_FULL : RUN_PARTIAL};
  command(DRIVER_OUTPUT, lines, sizeof lines);
  command(BORDER, border, 1);
  command(TEMP_SENSOR, internalSensor, 1);
  window();
  command(WRITE_OLD, full ? image : before, IMAGE_BYTES);
  window();
  command(WRITE_NEW, image, IMAGE_BYTES);
  command(UPDATE_CONTROL, run, 1);
  command(ACTIVATE);
  delay(1);
  full_ = full;
  busy_ = true;
  startedMs_ = millis();
  return true;
}

void Panel::sleep() {
  const uint8_t keepMemory[] = {0x01};
  command(DEEP_SLEEP, keepMemory, 1);
}

Panel::Status Panel::poll() {
  if (!busy_) return Status::Idle;
  uint32_t took = millis() - startedMs_;
  if (digitalRead(pins::EPD_BUSY) == HIGH) {
    if (took < (full_ ? FULL_TIMEOUT_MS : PARTIAL_TIMEOUT_MS)) return Status::Busy;
    busy_ = false;
    digitalWrite(pins::EPD_RST, LOW);  // stops it, booster included
    delay(1);
    digitalWrite(pins::EPD_RST, HIGH);
    return Status::Failed;
  }
  busy_ = false;
  if (took < SHORTEST_MS) return Status::Failed;
  lastRefreshMs_ = took;
  sleep();
  return Status::Idle;
}

}  // namespace epaper
#endif
