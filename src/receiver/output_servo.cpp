// The release on the servo receiver board (hardware/ReceiverServo): a servo pulls a
// pin out of the strop's eye. The rules are in lib/logic/src/servo_release.h; this
// runs them every 2 ms and drives the pins.
#include "board.h"

#if defined(BOARD_SCOTCH_RECEIVER_SERVO)

#include <Arduino.h>
#include <Preferences.h>

#include <atomic>

#include "link.h"
#include "output.h"
#include "packet.h"
#include "servo_release.h"

namespace output {

namespace {
using logic::PinPos;
using logic::ServoRelease;

constexpr uint32_t PERIOD_MS = 2;
constexpr uint32_t BENCH_BOOST_MS = 10000;
constexpr int PWM_CHANNEL = 0, PWM_HZ = 50, PWM_BITS = 14;

// loop() asks through these; only the task touches the servo.
std::atomic<bool> g_armed{false}, g_fire{false}, g_look{false}, g_usbReset{false}, g_reset{false};
std::atomic<uint32_t> g_boostUntil{0};
// Settings, two 16-bit numbers each so that the task never sees half a change.
std::atomic<uint32_t> g_levels{0}, g_angles{0};
// Answers.
std::atomic<bool> g_ready{false}, g_done{true}, g_worked{false}, g_limited{false}, g_wentHome{false};
std::atomic<int> g_tries{0};
std::atomic<uint8_t> g_flags{0};
std::atomic<uint32_t> g_pinMv{0}, g_pinReadings{0}, g_supplyMv{0};
std::atomic<PinPos> g_pin{PinPos::Unknown};
std::atomic<const char *> g_fault{nullptr}, g_note{nullptr};

Preferences g_prefs;

uint32_t pack(uint16_t a, uint16_t b) { return (uint32_t)a << 16 | b; }
logic::PinLevels levels() {
  uint32_t v = g_levels;
  logic::PinLevels l;
  l.homeMv = v >> 16;
  l.outMv = v & 0xFFFF;
  return l;
}
logic::ServoAngles angles() {
  uint32_t v = g_angles;
  logic::ServoAngles a;
  a.homeUs = v >> 16;
  a.releaseUs = v & 0xFFFF;
  return a;
}

void low(int pin) {
  digitalWrite(pin, LOW);
  pinMode(pin, OUTPUT);
  digitalWrite(pin, LOW);
}

void setPulse(ServoRelease::Pulse want) {
  static ServoRelease::Pulse now = ServoRelease::Pulse::Off;
  if (want == now) return;
  now = want;
  if (want == ServoRelease::Pulse::Off) {
    ledcDetachPin(pins::SRV_PWM);
    low(pins::SRV_PWM);
    return;
  }
  logic::ServoAngles a = angles();
  uint32_t us = want == ServoRelease::Pulse::Home ? a.homeUs : a.releaseUs;
  ledcSetup(PWM_CHANNEL, PWM_HZ, PWM_BITS);
  ledcWrite(PWM_CHANNEL, us * PWM_HZ * (1UL << PWM_BITS) / 1000000UL);
  ledcAttachPin(pins::SRV_PWM, PWM_CHANNEL);
}

void drive(const ServoRelease &s, bool benchBoost) {
  if (s.powerOn()) {
    board::holdPower(true);
    digitalWrite(pins::SRV_ARM, HIGH);
    setPulse(s.pulse());
    digitalWrite(pins::SRV_FIRE, HIGH);
    return;
  }
  digitalWrite(pins::SRV_FIRE, LOW);
  if (s.holdOn()) board::holdPower(true);
  if (s.boostOn() || benchBoost) digitalWrite(pins::SRV_ARM, HIGH);
  setPulse(s.pulse());
  if (!s.boostOn() && !benchBoost) digitalWrite(pins::SRV_ARM, LOW);
  if (!s.holdOn()) board::holdPower(false);
}

// The sensor sits 4 mm from the radio module: a reading taken while it sends is no good.
PinPos readPin() {
  if (radiolink::sending()) return PinPos::Unknown;
  board::hallPower(true);
  vTaskDelay(pdMS_TO_TICKS(2));
  uint32_t mv = board::hallMillivolts();
  board::hallPower(false);
  if (radiolink::sending()) return PinPos::Unknown;
  g_pinMv = mv;
  PinPos p = logic::classifyPin(mv, levels());
  g_pin = p;
  ++g_pinReadings;
  return p;
}

// Its own task, because sending a reply blocks loop() for a quarter of a second.
void servoTask(void *) {
  ServoRelease s;
  logic::UsbTwice usb;
  ServoRelease::Inputs in;
  ServoRelease::Fault lastFault = ServoRelease::Fault::None;
  bool wasArmed = false, firing = false, goingHome = false, checkPinFirst = false;
  for (;;) {
    in.armed = g_armed;
    if (in.armed && !wasArmed) in.cellMv = board::batteryMillivolts();
    wasArmed = in.armed;
    in.supplyMv = s.boostOn() ? board::servoSupplyMillivolts() : 0;
    if (s.boostOn()) g_supplyMv = in.supplyMv;
    in.limiting = s.powerOn() && digitalRead(pins::SRV_FLT) == LOW;
    in.pin = s.wantPin() ? readPin() : PinPos::Unknown;
    in.nowMs = millis();

    // Someone at the box asks for the arm to go home. By USB cable, only if the pin
    // isn't home: a box that is holding a line has nothing to reset.
    bool usbAsked = usb.update(board::usbPresent(), in.nowMs);
    if (usbAsked && !in.armed) {
      checkPinFirst = true;
      s.look();
    }
    bool home = g_reset.exchange(false);
    if (checkPinFirst && in.pin != PinPos::Unknown) {
      checkPinFirst = false;
      if (in.pin == PinPos::Home)
        g_note = "USB plugged in twice, but the pin is home: nothing to reset";
      else
        home = true;
    }
    if (home) {
      goingHome = s.goHome();
      if (!goingHome) g_note = "Reset refused: armed or moving";
    }

    if (g_look.exchange(false)) s.look();
    if (g_fire.exchange(false)) {
      s.fire();
      firing = true;
      goingHome = checkPinFirst = false;
    }
    s.update(in);

    bool bench = !s.moving() && !in.armed && (int32_t)(g_boostUntil - in.nowMs) > 0;
    drive(s, bench);

    if (firing && !s.moving()) {
      firing = false;
      g_worked = s.result() == ServoRelease::Result::PinOut;
      g_tries = s.tries();
      g_limited = s.limited();
      g_done = true;
    }
    if (goingHome && !s.moving()) {
      goingHome = false;
      g_wentHome = true;
    }
    if (s.fault() != lastFault && s.fault() != ServoRelease::Fault::None) g_fault = logic::servoFaultName(s.fault());
    lastFault = s.fault();
    g_ready = s.ready();
    g_flags = (s.supplyBad() ? proto::STATUS_FLAG_SUPPLY_FAULT : 0) | (s.cellLow() ? proto::STATUS_FLAG_LOW_BATTERY : 0) |
              (s.pinBlocksArming() ? proto::STATUS_FLAG_PIN_NOT_HOME : 0);
    board::redLed(s.ready() || s.moving());
    vTaskDelay(pdMS_TO_TICKS(PERIOD_MS));
  }
}

// A fresh reading for the console.
bool freshReading() {
  uint32_t before = g_pinReadings;
  g_look = true;
  for (uint32_t t0 = millis(); millis() - t0 < 200;) {
    delay(2);
    if (g_pinReadings != before) return true;
  }
  return false;
}

void setPinLevel(bool home) {
  if (g_armed) {
    Serial.println("Disarm first");
    return;
  }
  if (!freshReading()) {
    Serial.println("No pin reading");
    return;
  }
  logic::PinLevels l = levels();
  (home ? l.homeMv : l.outMv) = (uint16_t)g_pinMv.load();
  g_levels = pack(l.homeMv, l.outMv);
  g_prefs.putUInt("levels", g_levels);
  Serial.printf("Pin sensor: home %u mV, out %u mV. %s\n", l.homeMv, l.outMv,
                l.valid() ? "Saved." : "Saved, but it needs both, at least 200 mV apart.");
}
}  // namespace

void begin() {
  for (int pin : {pins::SRV_FIRE, pins::SRV_PWM, pins::SRV_ARM, pins::HALL_PWR}) low(pin);
  board::holdPower(false);
  pinMode(pins::SRV_FLT, INPUT_PULLUP);
  pinMode(pins::USB_DET, INPUT);
  pinMode(pins::LED_RED, OUTPUT);
  analogReadResolution(12);

  g_prefs.begin("servo", false);
  logic::ServoAngles a;
  g_levels = g_prefs.getUInt("levels", 0);
  g_angles = g_prefs.getUInt("angles", pack(a.homeUs, a.releaseUs));
  if (!angles().valid()) g_angles = pack(a.homeUs, a.releaseUs);
  xTaskCreate(servoTask, "servo", 4096, nullptr, 10, nullptr);
}

void arm(bool armed) { g_armed = armed; }
bool charged() { return g_ready; }
uint8_t statusFlags() { return g_flags; }
const char *takeFault() { return g_fault.exchange(nullptr); }
void look() { g_look = true; }

void fire(bool on) {
  if (!on) return;  // it switches itself off
  g_armed = false;
  g_done = false;
  g_fire = true;
}
bool done(uint32_t) { return g_done; }
bool worked() { return g_worked; }
bool onTime() { return g_tries == 1; }

bool askReset() {
  g_reset = true;
  return true;
}
bool takeReset() { return g_wentHome.exchange(false); }

bool command(const char *line) {
  unsigned home = 0, release = 0;
  if (!strcmp(line, "pin")) {
    if (freshReading()) print();
  } else if (!strcmp(line, "pin home")) {
    setPinLevel(true);
  } else if (!strcmp(line, "pin out")) {
    setPinLevel(false);
  } else if (sscanf(line, "servo %u %u", &home, &release) == 2) {
    logic::ServoAngles a;
    a.homeUs = home > 9999 ? 0 : home;
    a.releaseUs = release > 9999 ? 0 : release;
    if (g_armed || !a.valid()) {
      Serial.println("Refused: disarm first, and use 500 to 2500 us, at least 500 apart");
    } else {
      g_angles = pack(a.homeUs, a.releaseUs);
      g_prefs.putUInt("angles", g_angles);
      Serial.printf("Servo: home %u us, release %u us. Saved, nothing moved.\n", home, release);
    }
  } else if (!strcmp(line, "reset")) {
    askReset();
  } else if (!strcmp(line, "boost")) {
    g_boostUntil = millis() + BENCH_BOOST_MS;
    Serial.println("5 V boost on for 10 s if not armed. The servo stays off: TP12 about 5.06 V, TP13 0 V.");
  } else {
    return false;
  }
  return true;
}
const char *help() { return ", pin, pin home, pin out, servo <home us> <release us>, reset (arm goes home), boost"; }

void print() {
  logic::PinLevels l = levels();
  logic::ServoAngles a = angles();
  Serial.printf("Pin %s (%lu mV; home %u, out %u), %s\n", logic::pinPosName(g_pin), (unsigned long)g_pinMv.load(),
                l.homeMv, l.outMv, g_ready ? "ready to fire" : "not ready");
  Serial.printf("Servo home %u us, release %u us; supply last read %lu mV; last release: %d tries%s\n", a.homeUs,
                a.releaseUs, (unsigned long)g_supplyMv.load(), g_tries.load(), g_limited ? ", hit the current limit" : "");
}
void printNotes() {
  if (const char *note = g_note.exchange(nullptr)) Serial.println(note);
}

}  // namespace output

#endif
