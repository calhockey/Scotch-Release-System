#include "phone_status.h"

#include <string.h>

namespace phone {

namespace {

void put16(uint8_t *p, uint16_t v) {
  p[0] = v & 0xFF;
  p[1] = v >> 8;
}

void put32(uint8_t *p, uint32_t v) {
  for (int i = 0; i < 4; ++i) p[i] = (v >> (8 * i)) & 0xFF;
}

int8_t quarterDb(float snr) {
  float q = snr * 4.0f;
  if (q > 127) q = 127;
  if (q < -128) q = -128;
  return (int8_t)(q < 0 ? q - 0.5f : q + 0.5f);
}

}  // namespace

size_t encodeSummary(const logic::RemoteLogic &remote, const RemoteInfo &info, uint32_t nowMs, uint8_t *out,
                     size_t cap) {
  if (cap < RECORD_LEN) return 0;
  memset(out, 0, RECORD_LEN);
  out[0] = REC_SUMMARY;
  out[1] = PHONE_PROTO;
  out[2] = info.fwVersion;
  out[3] = (uint8_t)remote.phase();
  out[4] = remote.target();
  out[5] = (uint8_t)remote.rowCount();
  put16(out + 6, info.batteryMv);
  put32(out + 8, nowMs / 1000);
  if (remote.phase() == logic::Phase::Armed) {
    int32_t left = (int32_t)(remote.armExpiresMs() - nowMs) / 1000;
    out[12] = left <= 0 ? 0 : (left > 255 ? 255 : (uint8_t)left);
  }
  uint8_t flags = 0;
  if (remote.fireAllowed(nowMs)) flags |= SUMMARY_FIRE_ALLOWED;
  if (info.lowBattery) flags |= SUMMARY_LOW_BATTERY;
  if (info.armSwitchOn) flags |= SUMMARY_ARM_SWITCH_ON;
  out[13] = flags;
  out[14] = info.pollPeriodS > 255 ? 255 : (uint8_t)info.pollPeriodS;
  return RECORD_LEN;
}

size_t encodeNode(const logic::RemoteLogic &remote, int index, uint32_t nowMs, uint8_t *out, size_t cap) {
  if (cap < RECORD_LEN || index < 0 || index >= remote.rowCount()) return 0;
  const logic::ReceiverRow &r = remote.rows()[index];
  memset(out, 0, RECORD_LEN);
  out[0] = REC_NODE;
  out[1] = (uint8_t)index;
  out[2] = r.id;
  uint8_t flags = 0;
  if (r.heard) flags |= NODE_HEARD;
  if (r.lowBattery) flags |= NODE_LOW_BATTERY;
  if (r.targeted) flags |= NODE_TARGETED;
  out[3] = flags;
  out[4] = (uint8_t)r.state;
  out[5] = (uint8_t)r.result;
  put16(out + 6, r.batteryMv);
  put16(out + 8, (uint16_t)r.rssiDown);
  out[10] = (uint8_t)quarterDb(r.snrDown);
  out[11] = (uint8_t)r.rssiUp;
  out[12] = (uint8_t)quarterDb(r.snrUp);
  uint16_t age = AGE_NEVER;
  if (r.heard) {
    uint32_t s = (nowMs - r.lastHeardMs) / 1000;
    age = s >= AGE_NEVER ? AGE_NEVER - 1 : (uint16_t)s;
  }
  put16(out + 13, age);
  out[15] = r.attempts > 255 ? 255 : (uint8_t)r.attempts;
  return RECORD_LEN;
}

}  // namespace phone
