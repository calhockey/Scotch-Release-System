#pragma once
// Status records the Porterhouse sends to the phone dashboard over Bluetooth LE.
//
// Hardware free so the native tests cover it. The BLE side (src/remote/phone_ble.cpp)
// only moves these bytes; the dashboard page (dashboard/index.html) decodes them.
//
// GATT layout (custom 128-bit UUIDs, below):
//   service  SCOTCH status
//     status   read + notify   one record per value, 16 bytes (fits the default
//                              23-byte ATT MTU, so no MTU negotiation needed)
//     control  write           1 byte: CMD_SNAPSHOT or CMD_PING
//
// A snapshot is one Summary record followed by one Node record per receiver.
// The remote sends a snapshot every couple of seconds while a phone is connected,
// when the phase changes, and when the phone writes CMD_SNAPSHOT.
//
// Summary record, 16 bytes, little-endian:
//   0  REC_SUMMARY        6-7  remote battery mV     12  reserved, 0
//   1  PHONE_PROTO        8-11 remote uptime s       13  flags (SUMMARY_*)
//   2  remote fw version                             14  poll period s
//   3  phase (logic::Phase)                          15  reserved, 0
//   4  target (255 = ALL)
//   5  receiver count
//
// Node record, 16 bytes, little-endian:
//   0  REC_NODE           6-7  battery mV            12 snr up x4 (int8)
//   1  index (0..count-1) 8-9  rssi down dBm (int16) 13-14 seconds since heard
//   2  receiver ID        10   snr down x4 (int8)        (AGE_NEVER = not heard)
//   3  flags (NODE_*)     11   rssi up dBm (int8)    15 attempts this round
//   4  state (proto::RxState)
//   5  result (logic::Result)
//
// The phone can only ask for a snapshot or a status poll. Arming and firing stay
// on the physical switches.
#include <stddef.h>
#include <stdint.h>

#include "remote_logic.h"

namespace phone {

constexpr uint8_t PHONE_PROTO = 1;
constexpr size_t RECORD_LEN = 16;

constexpr const char *SERVICE_UUID = "b6575ebb-a001-43f5-8c67-d0c91930dcad";
constexpr const char *STATUS_UUID = "7bd17f11-83e4-464f-bb81-c531730aaaed";
constexpr const char *CONTROL_UUID = "97d2271f-549a-4940-b96c-f3a9acae351f";

constexpr uint8_t REC_SUMMARY = 1;
constexpr uint8_t REC_NODE = 2;

constexpr uint8_t CMD_SNAPSHOT = 1;
constexpr uint8_t CMD_PING = 2;

constexpr uint8_t SUMMARY_FIRE_ALLOWED = 0x01;
constexpr uint8_t SUMMARY_LOW_BATTERY = 0x02;
constexpr uint8_t SUMMARY_ARM_SWITCH_ON = 0x04;

constexpr uint8_t NODE_HEARD = 0x01;
constexpr uint8_t NODE_LOW_BATTERY = 0x02;
constexpr uint8_t NODE_TARGETED = 0x04;
constexpr uint8_t NODE_PASSED_ON = 0x08;  // reached through another receiver

constexpr uint16_t AGE_NEVER = 0xFFFF;

struct RemoteInfo {
  uint8_t fwVersion = 0;
  uint16_t batteryMv = 0;
  bool lowBattery = false;
  bool armSwitchOn = false;
  uint16_t pollPeriodS = 0;
};

// Each returns RECORD_LEN, or 0 if `cap` is too small or `index` out of range.
size_t encodeSummary(const logic::RemoteLogic &remote, const RemoteInfo &info, uint32_t nowMs, uint8_t *out,
                     size_t cap);
size_t encodeNode(const logic::RemoteLogic &remote, int index, uint32_t nowMs, uint8_t *out, size_t cap);

}  // namespace phone
