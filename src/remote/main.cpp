// Porterhouse: the handheld remote.
//
// Two builds: `remote` for the Heltec (OLED) and `transmitter_board` for the custom
// board (e-paper, red and green lights). display.h hides the difference in the screen.
//
// Controls:
//   ARM switch (toggle, GPIO4 to GND): on = arm the target, off = disarm.
//   FIRE button (GPIO6 to GND): hold 1 s to fire. Only works while every
//     target has answered ARMED, which is when the ARMED LED is on (GPIO35 on the
//     Heltec, the red one on the custom board).
//     While ARM is off, a tap cycles the target (ALL, then each Scotch) and a hold
//     goes back to ALL.
//   PRG: short press cycles the target too; long press pings. On the custom board
//     this is BOOT, inside the case.
// Serial console mirrors these for bench work: h for help.
// Phone: advertises over Bluetooth LE as "SCOTCH Porterhouse" for the status
//   dashboard (dashboard/index.html). Read-only status plus a "poll now"; arming
//   and firing stay on the physical switches.

#include <Arduino.h>
#include <Preferences.h>

#include "board.h"
#include "display.h"
#include "link.h"
#include "phone_ble.h"
#include "phone_status.h"
#include "remote_logic.h"
#include "remote_panel.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#error "include/secrets.h missing: run `python3 tools/gen_secrets.py` once per kit"
#endif

namespace {

constexpr uint8_t FW_VERSION = 6;
// The Scotch units in this kit. Adding a receiver means adding its ID here.
// Number them 1, 2, 3 ... with no gaps, in order along the line: one that can't hear
// us is reached through the nearest number first, and every round waits for the highest ID's slot.
constexpr uint8_t RECEIVER_IDS[] = {1, 2};
static_assert(logic::validIds(RECEIVER_IDS, sizeof RECEIVER_IDS),
              "RECEIVER_IDS: 1 to MAX_RECEIVERS different IDs, each from 1 to MAX_RECEIVERS");
constexpr uint32_t PRG_LONG_MS = 1500;
constexpr uint32_t POLL_MS = 30000;
constexpr uint32_t DEBOUNCE_MS = 50;
constexpr uint32_t SEQ_BLOCK = 100;
constexpr uint32_t BATTERY_PERIOD_MS = 10000;
constexpr uint16_t LOW_BATTERY_MV = 3500;

Preferences prefs;
logic::RemoteLogic *remote = nullptr;
uint32_t seqReservedUpTo = 0;
bool serialArm = false;  // arm from the console, as if the switch were on
uint16_t ownBatteryMv = 0;
int radioStatus = 0;
logic::FireControl fireControl;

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

#if defined(BOARD_SCOTCH_TRANSMITTER)
#define ROT_HELP ", rot (turn the screen)"
#else
#define ROT_HELP ""
#endif

void printRows() {
  for (int i = 0; i < remote->rowCount(); ++i) {
    const logic::ReceiverRow &r = remote->rows()[i];
    Serial.printf("  S%u: %s %s%s%s, %u mV%s, up %d dBm/%.1f dB, down %d dBm/%.1f dB\n", r.id,
                  proto::stateName(r.state), logic::resultName(r.result),
                  r.supplyFault ? " SUPPLY FAULT" : r.pinNotHome ? " PIN NOT HOME" : "", r.capLive ? " CAPACITOR LIVE" : "", r.batteryMv,
                  r.lowBattery ? " LOW" : "", r.rssiUp, r.snrUp, r.rssiDown, r.snrDown);
    if (r.via) Serial.printf("      reached through S%u\n", r.via);
  }
}

void applyArm(uint32_t now) { remote->armSwitch(armSw.state || serialArm, now); }

logic::PanelInfo panelInfo() {
  logic::PanelInfo p;
  p.batteryMv = ownBatteryMv;
  p.lowBattery = ownBatteryMv > 0 && ownBatteryMv < LOW_BATTERY_MV;
  p.armSwitchOn = armSw.state || serialArm;
  p.radioError = radioStatus;
#if defined(BOARD_SCOTCH_TRANSMITTER)
  p.usb = board::usbPresent();
#endif
  return p;
}

void lights(uint32_t now) {
#if defined(BOARD_SCOTCH_TRANSMITTER)
  logic::Lights l = logic::panelLights(*remote, now);
  board::redLed(l.red);
  board::led(l.green);
#else
  // The ARMED light: every target has confirmed, or the release is under way.
  board::led(remote->fireAllowed(now) || remote->phase() == logic::Phase::Firing);
#endif
}

void readBattery() {
  ownBatteryMv = board::batteryMillivolts();
#if defined(BOARD_SCOTCH_TRANSMITTER)
  static logic::BatteryCutoff cutoff;
  logic::PanelInfo p = panelInfo();
  if (!cutoff.update(ownBatteryMv, p.usb, p.armSwitchOn, remote->phase())) return;
  Serial.printf("Battery flat (%u mV): switching off until USB is plugged in\n", ownBatteryMv);
  display::showFlatBattery(ownBatteryMv);
  radiolink::sleep();
  board::sleepUntilUsb();
#endif
}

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
      Serial.printf("Radio %d, own battery %u mV, ARM %s, FIRE %s\n", radioStatus, board::batteryMillivolts(),
                    armSw.state ? "on" : "off", fireBtn.state ? "pressed" : "up");
      display::print();
      printRows();
#if defined(BOARD_SCOTCH_TRANSMITTER)
    } else if (line == "rot") {
      uint8_t turns = (prefs.getUChar("rot", display::DEFAULT_TURNS) + 1) % 4;
      prefs.putUChar("rot", turns);
      display::setRotation(turns);
      Serial.printf("Screen turned to %u, and saved\n", turns);
#endif
    } else if (line.length()) {
      Serial.println("Commands: arm, disarm, fire, ping, t (target), w <dBm>, s (status)" ROT_HELP);
    }
    line = "";
  }
}

}  // namespace

void setup() {
  board::requireRightBoard();
  board::init();
#if !defined(BOARD_SCOTCH_TRANSMITTER)
  // Pull-ups for the Heltec only. The custom board has its own, and on a receiver
  // board these same pins switch the solenoid supply and the coil.
  pinMode(pins::ARM_SWITCH, INPUT_PULLUP);
  pinMode(pins::FIRE_BUTTON, INPUT_PULLUP);
#endif
  Serial.begin(115200);
  prefs.begin("porterhouse", false);
  uint32_t firstSeq = prefs.getUInt("seq", 0);

  board::detectFem();
  radiolink::Settings ls;
  ls.outputDbm = 0;  // bench default; `w <dBm>` for field tests
  const proto::Key key = {SCOTCH_KIT_KEY};
  radioStatus = radiolink::begin(ls, SCOTCH_KIT_ID, key);

  logic::RemoteConfig cfg;
  cfg.kit = SCOTCH_KIT_ID;
  cfg.receiverCount = sizeof RECEIVER_IDS;
  for (int i = 0; i < cfg.receiverCount; ++i) cfg.receiverIds[i] = RECEIVER_IDS[i];
  cfg.air = radiolink::airtimes();
  cfg.slotMs = cfg.air.longest + 50;
  remote = new logic::RemoteLogic(cfg, firstSeq);
  reserveSeq();

  display::begin();
#if defined(BOARD_SCOTCH_TRANSMITTER)
  display::setRotation(prefs.getUChar("rot", display::DEFAULT_TURNS));
#endif

  // Read the switch once: if it is already on, RemoteLogic ignores it until it
  // has been switched off.
  delay(DEBOUNCE_MS + 5);
  armSw.update(millis());
  delay(DEBOUNCE_MS + 5);
  armSw.update(millis());
  remote->armSwitch(armSw.state, millis());

  Serial.printf("\n=== PORTERHOUSE remote fw %u ===\nkit %04X, radio %d, seq from %lu, airtime %lu ms\n", FW_VERSION,
                SCOTCH_KIT_ID, radioStatus, (unsigned long)firstSeq, (unsigned long)cfg.air.longest);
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
  switch (fireControl.update(fireBtn.state, armSw.state || serialArm, now)) {
    case logic::FireControl::Event::Fire:
      Serial.println(remote->fireButton(now) ? "FIRE: countdown started" : "FIRE refused: not every target armed");
      break;
    case logic::FireControl::Event::NextTarget: remote->cycleTarget(); break;
    case logic::FireControl::Event::TargetAll: remote->targetAll(); break;
    case logic::FireControl::Event::None: break;
  }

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

  // The screen goes first: on the custom board it only refreshes in a gap in the radio
  // traffic, and the radio then waits for it. Except for FIRE, which waits for nothing.
  display::loop(now, *remote, panelInfo(), fireBtn.raw || fireBtn.state);
  bool screenBusy = display::busy() && remote->phase() != logic::Phase::Firing;

  proto::Packet out;
  if (!screenBusy && remote->nextTx(now, out)) {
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
    readBattery();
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
  logic::PanelInfo own = panelInfo();
  phone::RemoteInfo info;
  info.fwVersion = FW_VERSION;
  info.batteryMv = own.batteryMv;
  info.lowBattery = own.lowBattery;
  info.armSwitchOn = own.armSwitchOn;
  info.pollPeriodS = POLL_MS / 1000;
  phoneble::loop(now, *remote, info);

  static logic::Phase lastPhase = logic::Phase::Idle;
  if (remote->phase() != lastPhase) {
    lastPhase = remote->phase();
    phoneble::requestSnapshot();
    Serial.printf("Phase %s\n", logic::phaseName(lastPhase));
    printRows();
  }

  lights(now);
  handleSerial(now);
}
