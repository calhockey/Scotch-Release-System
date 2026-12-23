// Scotch: the release receiver on the curtain rod.
//
// Listens all the time (front-end LNA bypassed), answers the Porterhouse, and
// releases only after ARM followed by FIRE while still armed, at the
// instant the FIRE countdown points to. Never transmits unprompted. Repeats a
// message for another receiver when the Porterhouse asks it to.
//
// Two builds: `receiver` for the Heltec (OLED, MOSFET on GPIO6) and
// `receiver_board` for the custom board (no screen, 20 V solenoid supply that
// must charge before it can fire). output.h hides the difference in the release.
//
// Serial console (115200): `id <1-254>` sets this unit's ID, `s` status, `h` help.

#include <Arduino.h>
#include <Preferences.h>
#if !defined(BOARD_SCOTCH_RECEIVER)
#include <U8g2lib.h>
#endif

#include "board.h"
#include "link.h"
#include "output.h"
#include "receiver_logic.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#error "include/secrets.h missing: run `python3 tools/gen_secrets.py` once per kit"
#endif

namespace {

constexpr uint8_t FW_VERSION = 4;
constexpr uint32_t BATTERY_PERIOD_MS = 10UL * 60 * 1000;
constexpr uint32_t LONG_PRESS_MS = 3000;

Preferences prefs;
logic::ReceiverLogic *rx = nullptr;
logic::Reply queued;
uint8_t myId = 0;
uint16_t batteryMv = 0;
uint32_t lastBatteryMs = 0;
int16_t lastRssi = 0;
float lastSnr = 0;

void readBattery() {
  batteryMv = board::batteryMillivolts();
  lastBatteryMs = millis();
}

#if defined(BOARD_SCOTCH_RECEIVER)

// No screen. The green LED says what the receiver is doing; the red one belongs
// to the solenoid supply (output.cpp) and is on while the capacitor is live.
void draw() {}
void screen(bool) {}
void updateUi(uint32_t now) {
  bool on = false;
  if (!myId) on = now % 200 < 100;                                          // fast flash: needs an ID
  else if (rx->state() == proto::RxState::Armed) on = true;                 // steady: armed
  else if (rx->state() == proto::RxState::Released) on = now % 1000 < 500;  // slow flash: released
  else on = now % 5000 < 30;                                                // a blip every 5 s: holding
  board::led(on);
}

#else

constexpr uint32_t SCREEN_ON_MS = 10000;
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, pins::OLED_RST, pins::OLED_SCL, pins::OLED_SDA);
uint32_t screenOffAt = 0;
bool screenOn = false;

void draw() {
  if (!screenOn) return;
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  char buf[32];
  snprintf(buf, sizeof buf, "SCOTCH %u  kit %04X", myId, SCOTCH_KIT_ID);
  oled.drawStr(0, 10, buf);
  oled.setFont(u8g2_font_10x20_tf);
  oled.drawStr(0, 32, proto::stateName(rx->state()));
  oled.setFont(u8g2_font_6x10_tf);
  snprintf(buf, sizeof buf, "Batt %u mV", batteryMv);
  oled.drawStr(0, 46, buf);
  snprintf(buf, sizeof buf, "Last %d dBm %.1f dB", lastRssi, lastSnr);
  oled.drawStr(0, 60, buf);
  oled.sendBuffer();
}

void screen(bool on) {
  if (on && !screenOn) {
    board::vext(true);
    delay(20);
    oled.begin();
  } else if (!on && screenOn) {
    oled.setPowerSave(1);
    board::vext(false);
  }
  screenOn = on;
  if (on) {
    screenOffAt = millis() + SCREEN_ON_MS;
    draw();
  }
}

void updateUi(uint32_t now) {
  if (screenOn && logic::reached(now, screenOffAt) && rx->state() != proto::RxState::Armed) screen(false);
}

#endif

void release() {
  // Pulse the output and watch the battery sag while it is on.
  uint16_t before = board::batteryMillivolts();
  uint16_t minMv = before;
  uint32_t t0 = millis();
  output::fire(true);
  board::led(true);
  while (millis() - t0 < output::PULSE_MS) {
    uint16_t v = board::batteryMillivolts();
    if (v < minMv) minMv = v;
  }
  output::fire(false);
  board::led(false);
  Serial.printf("RELEASED at %lu ms, battery %u -> min %u mV\n", (unsigned long)t0, before, minMv);
  output::print();
  batteryMv = before;
  queued = rx->fired(millis(), before, minMv);
  screen(true);
}

void handleSerial() {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') {
      line += c;
      continue;
    }
    line.trim();
    if (line.startsWith("id ")) {
      int id = line.substring(3).toInt();
      if (id >= 1 && id <= 254) {
        prefs.putUChar("id", id);
        prefs.putUInt("seq", 0);
        Serial.printf("ID set to %d. Rebooting.\n", id);
        delay(100);
        ESP.restart();
      }
      Serial.println("ID must be 1 to 254");
    } else if (line == "s") {
      Serial.printf("Scotch %u, kit %04X, state %s, battery %u mV, last seq %lu\n", myId, SCOTCH_KIT_ID,
                    proto::stateName(rx->state()), board::batteryMillivolts(), (unsigned long)rx->lastSeq());
      output::print();
    } else if (line.length()) {
      Serial.println("Commands: id <1-254>, s (status)");
    }
    line = "";
  }
}

}  // namespace

void setup() {
  // Release output off before anything else, once we know this pin is ours to
  // drive. The gate pull-down holds it off during reset; begin() keeps it off
  // from here on. A reboot never fires.
  board::requireRightBoard();
  output::begin();
  board::init();
  Serial.begin(115200);
  prefs.begin("scotch", false);
  myId = prefs.getUChar("id", 0);
  uint32_t lastSeq = prefs.getUInt("seq", 0);

  logic::ReceiverConfig cfg;
  cfg.id = myId ? myId : 254;
  cfg.kit = SCOTCH_KIT_ID;
  cfg.fwVersion = FW_VERSION;

  board::detectFem();
  radiolink::Settings ls;
  ls.outputDbm = 0;  // bench default; raise for field tests
  ls.rxPath = board::RxPath::Bypass;
  const proto::Key key = {SCOTCH_KIT_KEY};
  int st = radiolink::begin(ls, SCOTCH_KIT_ID, key);
  cfg.air = radiolink::airtimes();
  cfg.slotMs = cfg.air.longest + 50;
  rx = new logic::ReceiverLogic(cfg, lastSeq);

  readBattery();
  screen(true);
  delay(1500);
  Serial.printf("\n=== SCOTCH receiver fw %u ===\nID %u, kit %04X, radio %d, last seq %lu, slot %lu ms\n", FW_VERSION,
                myId, SCOTCH_KIT_ID, st, (unsigned long)lastSeq, (unsigned long)cfg.slotMs);
  if (!myId) Serial.println("No ID set: type `id <n>` (1-254). Commands are ignored until then.");
}

void loop() {
  uint32_t now = millis();

  radiolink::Received in;
  if (radiolink::poll(in)) {
    if (in.error == proto::DecodeError::Ok && !myId) {
      Serial.println("Ignoring command: no ID set");
    } else if (in.error == proto::DecodeError::Ok) {
      lastRssi = in.rssi;
      lastSnr = in.snr;
      if (in.packet.type == proto::Type::Ping || in.packet.type == proto::Type::Arm) readBattery();
      logic::RxInfo info{in.endMs, in.rssi, in.snr, batteryMv};
      info.charged = output::charged();
      info.flags = output::statusFlags();
      logic::Reply r = rx->onPacket(in.packet, info);
      Serial.printf("RX %s seq %lu -> %s\n", proto::typeName(in.packet.type), (unsigned long)in.packet.seq,
                    proto::stateName(rx->state()));
      if (rx->takePersistFlag()) prefs.putUInt("seq", rx->lastSeq());
      if (r.valid) queued = r;
      draw();
    } else {
      Serial.printf("RX dropped: %s (RSSI %d)\n", proto::decodeErrorName(in.error), in.rssi);
    }
  }

  if (rx->tick(millis())) release();
  if (const char *fault = output::takeFault()) {
    rx->supplyFault();
    Serial.printf("SOLENOID SUPPLY FAULT: %s. Disarmed.\n", fault);
  }
  output::arm(rx->state() == proto::RxState::Armed);

  proto::Packet copy;
  if (rx->nextPassOn(millis(), copy)) {
    radiolink::send(copy);
    Serial.printf("Passed on %s from %u to %u\n", proto::typeName(copy.type), copy.src, copy.dst);
  }
  if (queued.valid && logic::reached(millis(), queued.sendAtMs)) {
    rx->refresh(queued, millis(), output::charged(), output::statusFlags());
    radiolink::send(queued.packet);
    queued.valid = false;
  }

  // Local button: short press shows the screen, long press re-latches.
  static uint32_t pressedAt = 0;
  static bool longDone = false;
  if (board::buttonDown()) {
    if (!pressedAt) pressedAt = now ? now : 1;
    if (!longDone && now - pressedAt > LONG_PRESS_MS) {
      rx->localReset();
      longDone = true;
      Serial.println("Local reset: HOLDING");
      screen(true);
    }
  } else if (pressedAt) {
    if (!longDone) screen(true);
    pressedAt = 0;
    longDone = false;
  }

  updateUi(now);
  if (now - lastBatteryMs > BATTERY_PERIOD_MS) readBattery();
  handleSerial();
}
