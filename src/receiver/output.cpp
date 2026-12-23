#include "output.h"

#include <Arduino.h>

#include "board.h"

#if defined(BOARD_SCOTCH_RECEIVER)

#include <atomic>

#include "packet.h"
#include "solenoid_supply.h"

namespace output {

namespace {
using Fault = logic::SolenoidSupply::Fault;

constexpr uint32_t PERIOD_MS = 5;

std::atomic<bool> g_armed{false};
std::atomic<bool> g_charged{false};
std::atomic<uint32_t> g_capMv{0};
std::atomic<uint8_t> g_flags{proto::STATUS_FLAG_CAP_LIVE};  // until a reading says otherwise
std::atomic<Fault> g_newFault{Fault::None};

// Its own task, because sending a reply blocks loop() for a quarter of a second
// and a supply with a broken feedback divider must be stopped well before that.
void supplyTask(void *) {
  logic::SolenoidSupply supply;
  Fault last = Fault::None;
  bool failed = false;  // the last arm failed: reported until one works
  for (;;) {
    uint32_t mv = board::capMillivolts();
    supply.update(g_armed, mv, millis());
    digitalWrite(pins::SOL_ARM, supply.boostOn() ? HIGH : LOW);

    if (supply.fault() != last && supply.fault() != Fault::None) {
      failed = true;
      g_newFault = supply.fault();
    }
    last = supply.fault();
    if (supply.ready()) failed = false;

    g_capMv = mv;
    g_charged = supply.ready();
    g_flags = (failed ? proto::STATUS_FLAG_SUPPLY_FAULT : 0) | (supply.empty() ? 0 : proto::STATUS_FLAG_CAP_LIVE);
    board::redLed(!supply.empty());
    vTaskDelay(pdMS_TO_TICKS(PERIOD_MS));
  }
}
}  // namespace

void begin() {
  for (int pin : {pins::SOL_FIRE, pins::SOL_ARM}) {
    digitalWrite(pin, LOW);
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
  }
  analogReadResolution(12);
  pinMode(pins::LED_RED, OUTPUT);
  xTaskCreate(supplyTask, "solenoid", 4096, nullptr, 10, nullptr);
}

void arm(bool armed) { g_armed = armed; }
bool charged() { return g_charged; }
uint8_t statusFlags() { return g_flags; }

const char *takeFault() {
  Fault f = g_newFault.exchange(Fault::None);
  return f == Fault::None ? nullptr : logic::supplyFaultName(f);
}

void fire(bool on) {
  g_armed = false;  // the capacitor does the work from here
  digitalWrite(pins::SOL_FIRE, on ? HIGH : LOW);
}

void print() {
  Serial.printf("Solenoid capacitor %lu mV (%s), latch %s\n", (unsigned long)g_capMv.load(),
                g_charged                                 ? "ready to fire"
                : (g_flags & proto::STATUS_FLAG_CAP_LIVE) ? "LIVE"
                                                          : "safe",
                board::latchClosed() ? "closed" : "open");
}

}  // namespace output

#elif !defined(BOARD_SCOTCH_RECEIVER_SERVO)  // Heltec: one GPIO, always ready

namespace output {

void begin() {
  digitalWrite(pins::RELEASE_OUT, LOW);
  pinMode(pins::RELEASE_OUT, OUTPUT);
  digitalWrite(pins::RELEASE_OUT, LOW);
}
void arm(bool) {}
bool charged() { return true; }
uint8_t statusFlags() { return 0; }
const char *takeFault() { return nullptr; }
void fire(bool on) { digitalWrite(pins::RELEASE_OUT, on ? HIGH : LOW); }
void print() {}

}  // namespace output

#endif

#if !defined(BOARD_SCOTCH_RECEIVER_SERVO)  // both: a timed pulse, and nothing to see it with

namespace output {
void look() {}
bool done(uint32_t startedMs) { return millis() - startedMs >= PULSE_MS; }
bool worked() { return true; }
bool onTime() { return true; }
bool askReset() { return false; }
bool takeReset() { return false; }
bool command(const char *) { return false; }
const char *help() { return ""; }
void printNotes() {}
}  // namespace output

#endif
