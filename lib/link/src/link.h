#pragma once
// Radio link shared by the Porterhouse and the Scotch units: SX1262 setup,
// signed send, and receive with the RX-done time captured in the interrupt.
#include <stdint.h>

#include "board.h"
#include "packet.h"

namespace radiolink {

struct Settings {
  float freqMHz = 923.0f;  // placeholder inside AU 915-928 MHz; pick after a local scan
  float bwKHz = 125.0f;
  uint8_t sf = 9;
  uint8_t cr = 5;          // 4/5
  uint8_t syncWord = 0x3A; // not Meshtastic (0x2B) or LoRaWAN (0x12/0x34)
  uint16_t preamble = 16;
  int outputDbm = 0;       // at the antenna, capped by board::MAX_OUTPUT_DBM
  board::RxPath rxPath = board::RxPath::Bypass;
};

struct Received {
  proto::Packet packet;
  proto::DecodeError error;
  uint32_t endMs;   // when the packet finished arriving
  int16_t rssi;
  float snr;
};

// Returns the RadioLib status code (0 = OK).
int begin(const Settings &s, uint16_t kit, const proto::Key &key);
int setOutputDbm(int dbm);
void setRxPath(board::RxPath path);

// Signs and sends, then returns to receive. Blocks for the airtime.
int send(const proto::Packet &p);

// True if a packet arrived since the last call (decoded or not: check error).
bool poll(Received &out);

// Airtime in ms of a packet with this many payload bytes at the current settings.
uint32_t airtimeMs(size_t payloadLen = proto::MAX_PAYLOAD);
const Settings &settings();

}  // namespace radiolink
