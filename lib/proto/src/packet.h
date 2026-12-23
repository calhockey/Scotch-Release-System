#pragma once
// SCOTCH radio packet format (design section 7.3).
//
//   version 1 | type 1 | kit 2 | src 1 | dst 1 | seq 4 | via 0..1 | payload 0..8 | tag 8
//
// `via` is there only when a receiver passes the message along (type bit 0x40).
// That receiver repeats the packet once, with type bit 0x80 set and everything
// else the same, except that a FIRE countdown is worked out again for the later
// send. Every other field, the sequence number included, stays the sender's.
//
// Multi-byte fields are little-endian. The tag is HMAC-SHA256 over every byte
// before it, keyed with the 128-bit kit key, truncated to 8 bytes.
#include <stddef.h>
#include <stdint.h>

namespace proto {

constexpr uint8_t VERSION = 2;  // 2: messages can be passed along; version 1 units ignore them all
constexpr uint8_t ADDR_REMOTE = 0;
constexpr uint8_t ADDR_ALL = 255;
constexpr size_t HEADER_LEN = 10;
constexpr size_t TAG_LEN = 8;
constexpr size_t MAX_PAYLOAD = 8;
constexpr size_t MAX_PACKET = HEADER_LEN + 1 + MAX_PAYLOAD + TAG_LEN;  // 27, 26 when sent direct
constexpr size_t KEY_LEN = 16;

enum class Type : uint8_t {
  Ping = 1,
  Status = 2,
  Arm = 3,
  Disarm = 4,
  Fire = 5,
  Fired = 6,
  Reset = 7,
};
const char *typeName(Type t);

struct Key {
  uint8_t bytes[KEY_LEN];
};

struct Packet {
  Type type = Type::Ping;
  uint16_t kit = 0;
  uint8_t src = 0;
  uint8_t dst = 0;
  uint32_t seq = 0;        // a receiver's reply carries the seq of the command it answers
  uint8_t via = 0;         // the receiver that passes this message along, or 0
  bool passedOn = false;   // this is that receiver's copy
  uint8_t payloadLen = 0;
  uint8_t payload[MAX_PAYLOAD] = {};
};

// Returns the encoded length, or 0 if the packet is invalid.
size_t encode(const Packet &p, const Key &key, uint8_t *out, size_t cap);

enum class DecodeError : uint8_t { Ok, BadLength, BadVersion, WrongKit, BadTag, BadType };
const char *decodeErrorName(DecodeError e);

// The kit is checked before the tag so other kits' traffic is rejected cheaply.
DecodeError decode(const uint8_t *buf, size_t len, uint16_t kit, const Key &key, Packet &out);

// ---- Payloads -------------------------------------------------------------

enum class RxState : uint8_t { Holding = 0, Armed = 1, Released = 2 };
const char *stateName(RxState s);

struct StatusPayload {   // 8 bytes
  RxState state;
  uint16_t batteryMv;
  int8_t rssi;           // dBm of the packet being answered
  int8_t snrQuarterDb;   // SNR x 4
  uint8_t flags;         // STATUS_FLAG_*
  uint8_t fwVersion;
  uint8_t armSecondsLeft;
};
constexpr uint8_t STATUS_FLAG_LOW_BATTERY = 0x01;
constexpr uint8_t STATUS_FLAG_SUPPLY_FAULT = 0x02;  // the last arm failed: the solenoid's or servo's supply is wrong
constexpr uint8_t STATUS_FLAG_CAP_LIVE = 0x04;      // solenoid capacitor still charged: not safe to handle
constexpr uint8_t STATUS_FLAG_PIN_NOT_HOME = 0x08;  // won't arm: the pull-out pin isn't fully home, or its sensor isn't set up

struct FirePayload {     // 6 bytes
  uint32_t fireId;       // same in every copy of one fire command
  uint16_t countdownMs;  // from the end of this packet to the release instant
};

struct FiredPayload {    // 8 bytes
  uint32_t fireId;
  uint16_t batteryBeforeMv;
  uint16_t batteryMinMv;
};

void put(Packet &p, const StatusPayload &s);
void put(Packet &p, const FirePayload &f);
void put(Packet &p, const FiredPayload &f);
bool get(const Packet &p, StatusPayload &s);
bool get(const Packet &p, FirePayload &f);
bool get(const Packet &p, FiredPayload &f);

// ---- Replay protection ----------------------------------------------------

// Accepts a sequence number only if it is higher than every one accepted before.
class ReplayGuard {
 public:
  explicit ReplayGuard(uint32_t lastAccepted = 0) : last_(lastAccepted) {}
  bool accept(uint32_t seq) {
    if (seq <= last_) return false;
    last_ = seq;
    return true;
  }
  uint32_t last() const { return last_; }

 private:
  uint32_t last_;
};

// ---- Timing ---------------------------------------------------------------

// LoRa time on air in ms (Semtech AN1200.13), explicit header, CRC on.
uint32_t airtimeMs(size_t payloadLen, uint8_t sf, uint32_t bwHz, uint8_t cr, uint16_t preamble);

// Airtime of the packets the timing depends on. FIRE has its own, because its
// countdown runs from the end of the packet.
struct Airtimes {
  uint32_t longest;     // longest packet sent direct
  uint32_t longestVia;  // longest packet naming a receiver to pass it along
  uint32_t fire;
  uint32_t fireVia;
};
Airtimes airtimes(uint8_t sf, uint32_t bwHz, uint8_t cr, uint16_t preamble);

// Between the end of one packet and the answer or the passed-on copy.
constexpr uint32_t TURNAROUND_MS = 20;

}  // namespace proto
