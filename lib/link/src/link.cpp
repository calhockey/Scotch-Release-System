#include "link.h"

#include <Arduino.h>
#include <RadioLib.h>
#include <SPI.h>

namespace radiolink {

namespace {
SPIClass g_spi(FSPI);
SX1262 g_radio = new Module(pins::LORA_NSS, pins::LORA_DIO1, pins::LORA_RST, pins::LORA_BUSY, g_spi);
Settings g_settings;
uint16_t g_kit;
proto::Key g_key;
volatile bool g_rxFlag = false;
volatile uint32_t g_rxEndMs = 0;
volatile bool g_transmitting = false;

void IRAM_ATTR onDio1() {
  if (g_transmitting) return;
  g_rxEndMs = millis();
  g_rxFlag = true;
}

void startRx() {
  board::femRx(g_settings.rxPath);
  g_rxFlag = false;
  g_radio.startReceive();
}
}  // namespace

bool sending() { return g_transmitting; }
const Settings &settings() { return g_settings; }
SPIClass &bus() { return g_spi; }
void sleep() {
  g_radio.sleep();
  board::femOff();
}

int setOutputDbm(int dbm) {
  g_settings.outputDbm = dbm;
  return g_radio.setOutputPower(board::radioPowerFor(dbm));
}

void setRxPath(board::RxPath path) {
  g_settings.rxPath = path;
  startRx();
}

int begin(const Settings &s, uint16_t kit, const proto::Key &key) {
  g_settings = s;
  g_kit = kit;
  g_key = key;
  g_spi.begin(pins::LORA_SCK, pins::LORA_MISO, pins::LORA_MOSI, pins::LORA_NSS);
  int st = g_radio.begin(s.freqMHz, s.bwKHz, s.sf, s.cr, s.syncWord, board::radioPowerFor(s.outputDbm),
                         s.preamble, pins::LORA_TCXO_V);
  if (st != RADIOLIB_ERR_NONE) return st;
  g_radio.setDio2AsRfSwitch(true);  // DIO2 drives the front end's CPS pin
  g_radio.setCurrentLimit(140);
  g_radio.setCRC(true);
  g_radio.setDio1Action(onDio1);
  startRx();
  return RADIOLIB_ERR_NONE;
}

int send(const proto::Packet &p) {
  uint8_t buf[proto::MAX_PACKET];
  size_t n = proto::encode(p, g_key, buf, sizeof buf);
  if (n == 0) return RADIOLIB_ERR_PACKET_TOO_LONG;
  g_transmitting = true;
  board::femTx();
  int st = g_radio.transmit(buf, n);
  g_transmitting = false;
  startRx();
  return st;
}

bool poll(Received &out) {
  if (!g_rxFlag) return false;
  g_rxFlag = false;
  out.endMs = g_rxEndMs;
  uint8_t buf[proto::MAX_PACKET + 8];
  size_t len = g_radio.getPacketLength();
  if (len > sizeof buf) len = sizeof buf;
  int st = g_radio.readData(buf, len);
  out.rssi = (int16_t)g_radio.getRSSI();
  out.snr = g_radio.getSNR();
  startRx();
  if (st != RADIOLIB_ERR_NONE) {
    out.error = proto::DecodeError::BadLength;
    return true;
  }
  out.error = proto::decode(buf, len, g_kit, g_key, out.packet);
  return true;
}

proto::Airtimes airtimes() {
  return proto::airtimes(g_settings.sf, (uint32_t)(g_settings.bwKHz * 1000), g_settings.cr, g_settings.preamble);
}

}  // namespace radiolink
