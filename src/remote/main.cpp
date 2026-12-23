// Porterhouse: the handheld remote.
//
// Controls:
//   ARM switch (toggle, GPIO4 to GND): on = arm the target, off = disarm.
//   FIRE button (GPIO6 to GND): hold 1 s to fire. Only works while every
//     target has answered ARMED, which is when the ARMED LED (GPIO35) is on.
//   PRG: short press cycles the target (ALL, then each Scotch); long press pings.
// Serial console mirrors these for bench work: h for help.
// Phone: advertises over Bluetooth LE as "SCOTCH Porterhouse" for the status
//   dashboard (dashboard/index.html). Read-only status plus a "poll now"; arming
//   and firing stay on the physical switches.

#include <Arduino.h>
#include <Preferences.h>
#include <U8g2lib.h>

#include "board.h"
#include "link.h"
#include "phone_ble.h"
#include "phone_status.h"
#include "remote_logic.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#error "include/secrets.h missing: run `python3 tools/gen_secrets.py` once per kit"
#endif

namespace {

constexpr uint8_t FW_VERSION = 4;
// The Scotch units in this kit. Adding a receiver means adding its ID here.
// Number them 1, 2, 3 ... with no gaps, in order along the line: one that can't hear
// us is reached through the nearest number first, and every round waits for the highest ID's slot.
constexpr uint8_t RECEIVER_IDS[] = {1, 2};
static_assert(logic::validIds(RECEIVER_IDS, sizeof RECEIVER_IDS),
              "RECEIVER_IDS: 1 to MAX_RECEIVERS different IDs, each from 1 to MAX_RECEIVERS");
constexpr uint32_t FIRE_HOLD_MS = 1000;
constexpr uint32_t PRG_LONG_MS = 1500;
constexpr uint32_t POLL_MS = 30000;
constexpr uint32_t DEBOUNCE_MS = 50;
constexpr uint32_t SEQ_BLOCK = 100;
constexpr uint32_t BATTERY_PERIOD_MS = 10000;
constexpr uint16_t LOW_BATTERY_MV = 3500;

Preferences prefs;
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, pins::OLED_RST, pins::OLED_SCL, pins::OLED_SDA);
logic::RemoteLogic *remote = nullptr;
uint32_t seqReservedUpTo = 0;
bool serialArm = false;  // arm from the console, as if the switch were on
uint16_t ownBatteryMv = 0;

struct Debounced {
  explicit Debounced(int p) : pin(p) {}
  int pin;
  bool state = false;
  bool raw = false;
  uint32_t changedAt = 0;
  uint32_t since = 0;  // when `state` last changed
  bool update(uint32_t now) {
    bool r = digitalRead(pin) == LOW;
    if (r != raw) {
      raw = r;
      changedAt = now;
    }
    if (state != raw && now - changedAt >= DEBOUNCE_MS) {
      state = raw;
      since = now;
      return true;
    }
    return false;
  }
};
Debounced armSw(pins::ARM_SWITCH), fireBtn(pins::FIRE_BUTTON), prgBtn(pins::BUTTON_PRG);

void reserveSeq() {
  // The counter must never go backwards across a reboot, without a flash
  // write per packet: store the top of a block, start the next boot there.
  if (remote->lastSeq() + 10 >= seqReservedUpTo) {
    seqReservedUpTo = remote->lastSeq() + SEQ_BLOCK;
    prefs.putUInt("seq", seqReservedUpTo);
  }
}

const char *targetName(char *buf, size_t n) {
  if (remote->target() == logic::TARGET_ALL) return "ALL";
  snprintf(buf, n, "S%u", remote->target());
  return buf;
}

void draw(uint32_t now) {
  char buf[40], t[8];
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  const char *phase = logic::phaseName(remote->phase());
  if (remote->phase() == logic::Phase::Armed && remote->fireAllowed(now)) phase = "HOLD FIRE";
  if (remote->phase() == logic::Phase::Firing) {
    snprintf(buf, sizeof buf, "FIRING %.1fs", (int32_t)(remote->releaseAtMs() - now) / 1000.0f);
    phase = buf;
  }
  char head[40];
  snprintf(head, sizeof head, "%s > %s", targetName(t, sizeof t), phase);
  oled.drawStr(0, 9, head);
  if (remote->phase() == logic::Phase::Arming) {
    snprintf(buf, sizeof buf, "%d/%d", remote->countResult(logic::Result::Armed), remote->countTargeted());
    oled.drawStr(98, 9, buf);
  }
  // Five lines fit. With more receivers, show the four that most need attention
  // and a count of all of them.
  constexpr int LINES = 5;
  int order[LINES];
  bool all = remote->rowCount() <= LINES;
  int shown = remote->attentionOrder(order, all ? LINES : LINES - 1);
  if (all)
    for (int i = 0; i < shown; ++i) order[i] = i;  // keep the line order
  for (int i = 0; i < shown; ++i) {
    const logic::ReceiverRow &r = remote->rows()[order[i]];
    const char *word = logic::rowWord(r);
    if (r.heard) {
      unsigned age = (now - r.lastHeardMs) / 1000;
      snprintf(buf, sizeof buf, "S%-2u %-7.7s%4u%c%4d %us", r.id, word, r.batteryMv, r.lowBattery ? '!' : ' ',
               r.rssiDown, age > 999 ? 999 : age);
      if (r.via)  // the signal column gives way to who passes its messages along
        snprintf(buf, sizeof buf, "S%-2u %-7.7s%4u%c>S%-2u %us", r.id, word, r.batteryMv, r.lowBattery ? '!' : ' ',
                 r.via, age > 999 ? 999 : age);
    } else {
      snprintf(buf, sizeof buf, "S%-2u %-7.7s not heard", r.id, word);
    }
    oled.drawStr(0, 21 + i * 10, buf);
  }
  if (!all) {
    snprintf(buf, sizeof buf, "of %d: %dA %dR %dfail", remote->rowCount(), remote->countState(proto::RxState::Armed),
             remote->countState(proto::RxState::Released), remote->countResult(logic::Result::Failed));
    oled.drawStr(0, 21 + (LINES - 1) * 10, buf);
  }
  oled.sendBuffer();
}

void printRows() {
  for (int i = 0; i < remote->rowCount(); ++i) {
    const logic::ReceiverRow &r = remote->rows()[i];
    Serial.printf("  S%u: %s %s%s%s, %u mV%s, up %d dBm/%.1f dB, down %d dBm/%.1f dB\n", r.id,
                  proto::stateName(r.state), logic::resultName(r.result),
                  r.supplyFault ? " SOLENOID SUPPLY FAULT" : "", r.capLive ? " CAPACITOR LIVE" : "", r.batteryMv,
                  r.lowBattery ? " LOW" : "", r.rssiUp, r.snrUp, r.rssiDown, r.snrDown);
    if (r.via) Serial.printf("      reached through S%u\n", r.via);
  }
}

void applyArm(uint32_t now) { remote->armSwitch(armSw.state || serialArm, now); }

void handleSerial(uint32_t now) {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') {
      line += c;
      continue;
    }
    line.trim();
    if (line == "arm") {
      serialArm = false;
      applyArm(now);  // the switch rule: must be seen off first
      serialArm = true;
      applyArm(now);
    } else if (line == "disarm") {
      serialArm = false;
      applyArm(now);
    } else if (line == "fire") {
      Serial.println(remote->fireButton(now) ? "FIRE: countdown started" : "FIRE refused: not every target armed");
    } else if (line == "ping") {
      remote->ping(now);
    } else if (line == "t") {
      remote->cycleTarget();
    } else if (line.startsWith("w ")) {
      radiolink::setOutputDbm(line.substring(2).toInt());
    } else if (line == "s") {
      Serial.printf("Phase %s\n", logic::phaseName(remote->phase()));
      printRows();
    } else if (line.length()) {
      Serial.println("Commands: arm, disarm, fire, ping, t (target), w <dBm>, s (status)");
    }
    line = "";
  }
}

}  // namespace

void setup() {
  board::requireRightBoard();
  board::init();
  // Pull-ups for the Heltec only. The custom transmitter board has its own 10k
  // ones: its build must use plain INPUT here, because on a receiver board these
  // same pins switch the solenoid supply and the coil.
  pinMode(pins::ARM_SWITCH, INPUT_PULLUP);
  pinMode(pins::FIRE_BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
  prefs.begin("porterhouse", false);
  uint32_t firstSeq = prefs.getUInt("seq", 0);

  board::detectFem();
  radiolink::Settings ls;
  ls.outputDbm = 0;  // bench default; `w <dBm>` for field tests
  const proto::Key key = {SCOTCH_KIT_KEY};
  int st = radiolink::begin(ls, SCOTCH_KIT_ID, key);

  logic::RemoteConfig cfg;
  cfg.kit = SCOTCH_KIT_ID;
  cfg.receiverCount = sizeof RECEIVER_IDS;
  for (int i = 0; i < cfg.receiverCount; ++i) cfg.receiverIds[i] = RECEIVER_IDS[i];
  cfg.air = radiolink::airtimes();
  cfg.slotMs = cfg.air.longest + 50;
  remote = new logic::RemoteLogic(cfg, firstSeq);
  reserveSeq();

  board::vext(true);
  delay(20);
  oled.begin();

  // Read the switch once: if it is already on, RemoteLogic ignores it until it
  // has been switched off.
  delay(DEBOUNCE_MS + 5);
  armSw.update(millis());
  delay(DEBOUNCE_MS + 5);
  armSw.update(millis());
  remote->armSwitch(armSw.state, millis());

  Serial.printf("\n=== PORTERHOUSE remote fw %u ===\nkit %04X, radio %d, seq from %lu, airtime %lu ms\n", FW_VERSION,
                SCOTCH_KIT_ID, st, (unsigned long)firstSeq, (unsigned long)cfg.air.longest);
  Serial.printf("Up to %d receivers can pass messages along at this radio setting\n", remote->maxHelpers());
  if (armSw.state) Serial.println("ARM switch is on at power-up: switch it off, then on, to arm.");
  ownBatteryMv = board::batteryMillivolts();
  phoneble::begin("SCOTCH Porterhouse");
  Serial.println("Bluetooth: advertising as SCOTCH Porterhouse");
  remote->ping(millis());
}

void loop() {
  uint32_t now = millis();

  if (armSw.update(now)) {
    Serial.printf("ARM switch %s\n", armSw.state ? "ON" : "OFF");
    if (!armSw.state) serialArm = false;
    applyArm(now);
  }

  fireBtn.update(now);
  static bool fireUsed = false;
  if (fireBtn.state && !fireUsed && now - fireBtn.since >= FIRE_HOLD_MS) {
    fireUsed = true;
    Serial.println(remote->fireButton(now) ? "FIRE: countdown started" : "FIRE refused: not every target armed");
  }
  if (!fireBtn.state) fireUsed = false;

  static bool prgLongDone = false;
  if (prgBtn.update(now) && !prgBtn.state) {
    if (!prgLongDone) remote->cycleTarget();
    prgLongDone = false;
  }
  if (prgBtn.state && !prgLongDone && now - prgBtn.since >= PRG_LONG_MS) {
    prgLongDone = true;
    remote->ping(now);
  }

  static uint32_t lastPoll = 0;
  if (now - lastPoll > POLL_MS) {
    lastPoll = now;
    remote->ping(now);
  }

  proto::Packet out;
  if (remote->nextTx(now, out)) {
    int st = radiolink::send(out);
    Serial.printf("TX %s to %u", proto::typeName(out.type), out.dst);
    if (out.via) Serial.printf(" through S%u", out.via);
    Serial.printf(" seq %lu -> %d\n", (unsigned long)out.seq, st);
    reserveSeq();
  }

  radiolink::Received in;
  if (radiolink::poll(in)) {
    if (in.error == proto::DecodeError::Ok) {
      remote->onPacket(in.packet, in.rssi, in.snr, in.endMs);
      Serial.printf("RX %s from S%u", proto::typeName(in.packet.type), in.packet.src);
      if (in.packet.passedOn) Serial.printf(" through S%u", in.packet.via);
      Serial.printf(" (%d dBm, %.1f dB)\n", in.rssi, in.snr);
    } else {
      Serial.printf("RX dropped: %s\n", proto::decodeErrorName(in.error));
    }
  }

  static uint32_t lastBattery = 0;
  if (now - lastBattery > BATTERY_PERIOD_MS) {
    lastBattery = now;
    ownBatteryMv = board::batteryMillivolts();
  }

  static bool phoneWasConnected = false;
  if (phoneble::connected() != phoneWasConnected) {
    phoneWasConnected = phoneble::connected();
    Serial.printf("Phone %s\n", phoneWasConnected ? "connected" : "disconnected");
  }
  if (phoneble::takePingRequest(now)) {
    Serial.println("Phone asked for a poll");
    remote->ping(now);
  }
  phone::RemoteInfo info;
  info.fwVersion = FW_VERSION;
  info.batteryMv = ownBatteryMv;
  info.lowBattery = ownBatteryMv > 0 && ownBatteryMv < LOW_BATTERY_MV;
  info.armSwitchOn = armSw.state || serialArm;
  info.pollPeriodS = POLL_MS / 1000;
  phoneble::loop(now, *remote, info);

  static logic::Phase lastPhase = logic::Phase::Idle;
  if (remote->phase() != lastPhase) {
    lastPhase = remote->phase();
    phoneble::requestSnapshot();
    Serial.printf("Phase %s\n", logic::phaseName(lastPhase));
    printRows();
  }

  static uint32_t lastDraw = 0;
  if (now - lastDraw > 200) {
    lastDraw = now;
    draw(now);
  }
  // The ARMED light: every target has confirmed, or the release is under way.
  board::led(remote->fireAllowed(now) || remote->phase() == logic::Phase::Firing);
  handleSerial(now);
}
