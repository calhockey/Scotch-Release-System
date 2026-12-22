// Bring-up firmware for the Heltec WiFi LoRa 32 V4.3.1.
//
// Flash the same build to every board. It checks the LED, OLED, battery reading
// and front end, starts the SX1262, then runs a simple ping-pong link test:
//   - PRG button or serial 'p': send a PING
//   - every board that hears a PING answers with a PONG carrying the RSSI/SNR it saw
// Serial commands (115200 baud): h for help.
//
// Not the release protocol: no authentication, no release output. Bench use only.

#include <Arduino.h>
#include <RadioLib.h>
#include <SPI.h>
#include <U8g2lib.h>
#include <Wire.h>

#include "board.h"

namespace {

// Radio starting point from the design (section 7.2). Channel to be chosen
// after a local scan; 923.0 MHz is a placeholder inside the AU 915-928 MHz band.
constexpr float kFreqMHz = 923.0f;
constexpr float kBwKHz = 125.0f;
constexpr uint8_t kSf = 9;
constexpr uint8_t kCr = 5;
constexpr uint8_t kSyncWord = 0x3A;  // not Meshtastic (0x2B) or LoRaWAN (0x12/0x34)
constexpr uint16_t kPreamble = 16;
constexpr int kBenchOutputDbm = 0;  // lowest useful setting on the bench

SPIClass loraSpi(FSPI);
SX1262 radio = new Module(pins::LORA_NSS, pins::LORA_DIO1, pins::LORA_RST, pins::LORA_BUSY, loraSpi);
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, pins::OLED_RST, pins::OLED_SCL, pins::OLED_SDA);

volatile bool g_rxFlag = false;
board::FemType g_fem;
board::RxPath g_rxPath = board::RxPath::Bypass;
int g_outputDbm = kBenchOutputDbm;
uint32_t g_nodeId = 0;
uint32_t g_pingSeq = 0;
int g_radioState = RADIOLIB_ERR_UNKNOWN;

String g_lastLine1 = "-", g_lastLine2 = "";

void IRAM_ATTR onDio1() { g_rxFlag = true; }

uint16_t shortId() { return (uint16_t)(g_nodeId & 0xFFFF); }

void draw() {
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  char buf[32];
  snprintf(buf, sizeof buf, "ID %04X  %s", shortId(), g_fem == board::FemType::KCT8103L ? "V4.3" : "V4.2?");
  oled.drawStr(0, 10, buf);
  snprintf(buf, sizeof buf, "Batt %u mV", board::batteryMillivolts());
  oled.drawStr(0, 22, buf);
  snprintf(buf, sizeof buf, "%s %ddBm %s", g_radioState == RADIOLIB_ERR_NONE ? "Radio OK" : "Radio ERR",
           g_outputDbm, g_rxPath == board::RxPath::Lna ? "LNA" : "BYP");
  oled.drawStr(0, 34, buf);
  oled.drawStr(0, 48, g_lastLine1.c_str());
  oled.drawStr(0, 60, g_lastLine2.c_str());
  oled.sendBuffer();
}

void startRx() {
  board::femRx(g_rxPath);
  g_rxFlag = false;
  int st = radio.startReceive();
  if (st != RADIOLIB_ERR_NONE) Serial.printf("startReceive failed: %d\n", st);
}

int applyPower() {
  int8_t setting = board::radioPowerFor(g_outputDbm);
  int st = radio.setOutputPower(setting);
  Serial.printf("TX power: SX1262 setting %d dBm -> ~%d dBm at antenna (cap %d)\n", setting,
                board::estimatedOutputDbm(setting), board::MAX_OUTPUT_DBM);
  return st;
}

void send(const char *msg) {
  board::femTx();
  board::led(true);
  uint32_t t0 = millis();
  int st = radio.transmit((const uint8_t *)msg, strlen(msg));
  board::led(false);
  Serial.printf("TX \"%s\" -> %d (%lu ms)\n", msg, st, (unsigned long)(millis() - t0));
  startRx();
}

void sendPing() {
  char msg[40];
  snprintf(msg, sizeof msg, "PING %04X %lu", shortId(), (unsigned long)++g_pingSeq);
  send(msg);
  g_lastLine1 = "Ping sent #" + String(g_pingSeq);
  g_lastLine2 = "";
  draw();
}

void handlePacket() {
  g_rxFlag = false;
  uint8_t buf[64];
  size_t len = radio.getPacketLength();
  if (len >= sizeof buf) len = sizeof buf - 1;
  int st = radio.readData(buf, len);
  float rssi = radio.getRSSI(), snr = radio.getSNR();
  if (st != RADIOLIB_ERR_NONE) {
    Serial.printf("RX error %d (RSSI %.0f)\n", st, rssi);
    startRx();
    return;
  }
  buf[len] = 0;
  const char *msg = (const char *)buf;
  Serial.printf("RX \"%s\" RSSI %.1f dBm SNR %.1f dB\n", msg, rssi, snr);

  unsigned from = 0;
  unsigned long seq = 0;
  if (sscanf(msg, "PING %x %lu", &from, &seq) == 2) {
    char reply[48];
    snprintf(reply, sizeof reply, "PONG %04X %04X %lu %.0f %.1f", shortId(), from, seq, rssi, snr);
    delay(50 + (shortId() % 8) * 300);  // crude slot so several boards don't collide
    send(reply);
    g_lastLine1 = "Ping from " + String(from, HEX);
    g_lastLine2 = "RSSI " + String(rssi, 0) + " SNR " + String(snr, 1);
  } else {
    unsigned to = 0;
    float theirRssi = 0, theirSnr = 0;
    if (sscanf(msg, "PONG %x %x %lu %f %f", &from, &to, &seq, &theirRssi, &theirSnr) == 5 && to == shortId()) {
      g_lastLine1 = String(from, HEX) + " up " + String(theirRssi, 0) + "/" + String(theirSnr, 1);
      g_lastLine2 = "down " + String(rssi, 0) + "/" + String(snr, 1);
    }
    startRx();
  }
  draw();
}

void help() {
  Serial.println(F("Commands:\n"
                   "  p        send PING\n"
                   "  b        read battery\n"
                   "  l        toggle receive path (LNA / bypass)\n"
                   "  w <dBm>  set target output at the antenna (capped)\n"
                   "  i        board info\n"
                   "  h        this help"));
}

void info() {
  Serial.printf("Node %04X (MAC %012llX)\n", shortId(), ESP.getEfuseMac());
  Serial.printf("Front end: %s\n", board::femName(g_fem));
  Serial.printf("Flash %u MB, PSRAM %u KB\n", ESP.getFlashChipSize() >> 20, ESP.getPsramSize() >> 10);
  Serial.printf("Radio init: %d, %.1f MHz SF%u BW%.0f CR4/%u sync 0x%02X\n", g_radioState, kFreqMHz, kSf, kBwKHz,
                kCr, kSyncWord);
  Serial.printf("RX path: %s\n", g_rxPath == board::RxPath::Lna ? "LNA" : "bypass");
  Serial.printf("Battery: %u mV\n", board::batteryMillivolts());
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
    if (line.length() == 0) continue;
    switch (line[0]) {
      case 'p': sendPing(); break;
      case 'b': Serial.printf("Battery: %u mV\n", board::batteryMillivolts()); break;
      case 'l':
        g_rxPath = g_rxPath == board::RxPath::Lna ? board::RxPath::Bypass : board::RxPath::Lna;
        Serial.printf("RX path now %s\n", g_rxPath == board::RxPath::Lna ? "LNA" : "bypass");
        startRx();
        break;
      case 'w':
        g_outputDbm = line.substring(1).toInt();
        applyPower();
        startRx();
        break;
      case 'i': info(); break;
      default: help();
    }
    line = "";
    draw();
  }
}

}  // namespace

void setup() {
  board::requireRightBoard();
  board::init();
  Serial.begin(115200);
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 2000) delay(10);
  g_nodeId = (uint32_t)(ESP.getEfuseMac() >> 24);

  // LED blink: proves the board runs.
  for (int i = 0; i < 3; ++i) {
    board::led(true);
    delay(100);
    board::led(false);
    delay(100);
  }

  board::vext(true);
  delay(50);
  oled.begin();

  g_fem = board::detectFem();

  loraSpi.begin(pins::LORA_SCK, pins::LORA_MISO, pins::LORA_MOSI, pins::LORA_NSS);
  g_radioState = radio.begin(kFreqMHz, kBwKHz, kSf, kCr, kSyncWord, board::radioPowerFor(kBenchOutputDbm),
                             kPreamble, pins::LORA_TCXO_V);
  if (g_radioState == RADIOLIB_ERR_NONE) {
    radio.setDio2AsRfSwitch(true);  // DIO2 drives the front end's CPS pin
    radio.setCurrentLimit(140);
    radio.setCRC(true);
    radio.setDio1Action(onDio1);
    applyPower();
    startRx();
  }

  Serial.println(F("\n=== SCOTCH bring-up ==="));
  info();
  help();
  draw();
}

void loop() {
  static bool lastBtn = false;
  static uint32_t lastDraw = 0;

  bool btn = board::buttonDown();
  if (btn && !lastBtn) sendPing();
  lastBtn = btn;

  if (g_rxFlag) handlePacket();
  handleSerial();

  if (millis() - lastDraw > 5000) {
    lastDraw = millis();
    draw();
  }
  delay(5);
}
