#include "packet.h"

#include <math.h>
#include <string.h>

#include "sha256.h"

namespace proto {

namespace {
constexpr uint8_t TYPE_PASSED_ON = 0x80, TYPE_VIA = 0x40, TYPE_MASK = 0x3F;

void put16(uint8_t *p, uint16_t v) {
  p[0] = v;
  p[1] = v >> 8;
}
void put32(uint8_t *p, uint32_t v) {
  for (int i = 0; i < 4; ++i) p[i] = v >> (8 * i);
}
uint16_t get16(const uint8_t *p) { return p[0] | (uint16_t)p[1] << 8; }
uint32_t get32(const uint8_t *p) {
  return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

void tag(const Key &key, const uint8_t *msg, size_t len, uint8_t out[TAG_LEN]) {
  uint8_t full[32];
  hmacSha256(key.bytes, KEY_LEN, msg, len, full);
  memcpy(out, full, TAG_LEN);
}

bool tagEqual(const uint8_t *a, const uint8_t *b) {
  uint8_t diff = 0;  // constant time
  for (size_t i = 0; i < TAG_LEN; ++i) diff |= a[i] ^ b[i];
  return diff == 0;
}

bool validType(uint8_t t) { return t >= (uint8_t)Type::Ping && t <= (uint8_t)Type::Reset; }
}  // namespace

const char *typeName(Type t) {
  switch (t) {
    case Type::Ping: return "PING";
    case Type::Status: return "STATUS";
    case Type::Arm: return "ARM";
    case Type::Disarm: return "DISARM";
    case Type::Fire: return "FIRE";
    case Type::Fired: return "FIRED";
    case Type::Reset: return "RESET";
  }
  return "?";
}

const char *decodeErrorName(DecodeError e) {
  switch (e) {
    case DecodeError::Ok: return "ok";
    case DecodeError::BadLength: return "bad length";
    case DecodeError::BadVersion: return "bad version";
    case DecodeError::WrongKit: return "wrong kit";
    case DecodeError::BadTag: return "bad tag";
    case DecodeError::BadType: return "bad type";
  }
  return "?";
}

const char *stateName(RxState s) {
  switch (s) {
    case RxState::Holding: return "HOLDING";
    case RxState::Armed: return "ARMED";
    case RxState::Released: return "RELEASED";
  }
  return "?";
}

size_t encode(const Packet &p, const Key &key, uint8_t *out, size_t cap) {
  if (p.payloadLen > MAX_PAYLOAD) return 0;
  if (p.passedOn && !p.via) return 0;
  size_t head = HEADER_LEN + (p.via ? 1 : 0);
  size_t len = head + p.payloadLen + TAG_LEN;
  if (cap < len) return 0;
  out[0] = VERSION;
  out[1] = (uint8_t)p.type | (p.via ? TYPE_VIA : 0) | (p.passedOn ? TYPE_PASSED_ON : 0);
  put16(out + 2, p.kit);
  out[4] = p.src;
  out[5] = p.dst;
  put32(out + 6, p.seq);
  if (p.via) out[HEADER_LEN] = p.via;
  memcpy(out + head, p.payload, p.payloadLen);
  tag(key, out, head + p.payloadLen, out + head + p.payloadLen);
  return len;
}

DecodeError decode(const uint8_t *buf, size_t len, uint16_t kit, const Key &key, Packet &out) {
  if (len < HEADER_LEN + TAG_LEN || len > MAX_PACKET) return DecodeError::BadLength;
  if (buf[0] != VERSION) return DecodeError::BadVersion;
  if (get16(buf + 2) != kit) return DecodeError::WrongKit;
  size_t body = len - TAG_LEN;
  uint8_t expect[TAG_LEN];
  tag(key, buf, body, expect);
  if (!tagEqual(expect, buf + body)) return DecodeError::BadTag;
  if (!validType(buf[1] & TYPE_MASK)) return DecodeError::BadType;
  bool hasVia = buf[1] & TYPE_VIA;
  bool passedOn = buf[1] & TYPE_PASSED_ON;
  size_t head = HEADER_LEN + (hasVia ? 1 : 0);
  if (body < head || body - head > MAX_PAYLOAD) return DecodeError::BadLength;
  uint8_t via = hasVia ? buf[HEADER_LEN] : 0;
  if (hasVia ? via == 0 || via == ADDR_ALL : passedOn) return DecodeError::BadType;
  out.type = (Type)(buf[1] & TYPE_MASK);
  out.via = via;
  out.passedOn = passedOn;
  out.kit = kit;
  out.src = buf[4];
  out.dst = buf[5];
  out.seq = get32(buf + 6);
  out.payloadLen = body - head;
  memset(out.payload, 0, MAX_PAYLOAD);
  memcpy(out.payload, buf + head, out.payloadLen);
  return DecodeError::Ok;
}

void put(Packet &p, const StatusPayload &s) {
  p.payload[0] = (uint8_t)s.state;
  put16(p.payload + 1, s.batteryMv);
  p.payload[3] = (uint8_t)s.rssi;
  p.payload[4] = (uint8_t)s.snrQuarterDb;
  p.payload[5] = s.flags;
  p.payload[6] = s.fwVersion;
  p.payload[7] = s.armSecondsLeft;
  p.payloadLen = 8;
}

void put(Packet &p, const FirePayload &f) {
  put32(p.payload, f.fireId);
  put16(p.payload + 4, f.countdownMs);
  p.payloadLen = 6;
}

void put(Packet &p, const FiredPayload &f) {
  put32(p.payload, f.fireId);
  put16(p.payload + 4, f.batteryBeforeMv);
  put16(p.payload + 6, f.batteryMinMv);
  p.payloadLen = 8;
}

bool get(const Packet &p, StatusPayload &s) {
  if (p.type != Type::Status || p.payloadLen != 8 || p.payload[0] > (uint8_t)RxState::Released) return false;
  s.state = (RxState)p.payload[0];
  s.batteryMv = get16(p.payload + 1);
  s.rssi = (int8_t)p.payload[3];
  s.snrQuarterDb = (int8_t)p.payload[4];
  s.flags = p.payload[5];
  s.fwVersion = p.payload[6];
  s.armSecondsLeft = p.payload[7];
  return true;
}

bool get(const Packet &p, FirePayload &f) {
  if (p.type != Type::Fire || p.payloadLen != 6) return false;
  f.fireId = get32(p.payload);
  f.countdownMs = get16(p.payload + 4);
  return true;
}

bool get(const Packet &p, FiredPayload &f) {
  if (p.type != Type::Fired || p.payloadLen != 8) return false;
  f.fireId = get32(p.payload);
  f.batteryBeforeMv = get16(p.payload + 4);
  f.batteryMinMv = get16(p.payload + 6);
  return true;
}

uint32_t airtimeMs(size_t payloadLen, uint8_t sf, uint32_t bwHz, uint8_t cr, uint16_t preamble) {
  double tsym = (double)(1u << sf) / bwHz * 1000.0;
  int de = (tsym > 16.0) ? 1 : 0;  // low data rate optimisation
  double num = 8.0 * payloadLen - 4.0 * sf + 28 + 16;  // CRC on, explicit header
  double den = 4.0 * (sf - 2 * de);
  double nPayload = 8 + fmax(ceil(num / den) * cr, 0.0);
  double t = (preamble + 4.25) * tsym + nPayload * tsym;
  return (uint32_t)ceil(t);
}

Airtimes airtimes(uint8_t sf, uint32_t bwHz, uint8_t cr, uint16_t preamble) {
  constexpr size_t FIRE_LEN = HEADER_LEN + 6 + TAG_LEN;
  Airtimes a;
  a.longest = airtimeMs(MAX_PACKET - 1, sf, bwHz, cr, preamble);
  a.longestVia = airtimeMs(MAX_PACKET, sf, bwHz, cr, preamble);
  a.fire = airtimeMs(FIRE_LEN, sf, bwHz, cr, preamble);
  a.fireVia = airtimeMs(FIRE_LEN + 1, sf, bwHz, cr, preamble);
  return a;
}

}  // namespace proto
