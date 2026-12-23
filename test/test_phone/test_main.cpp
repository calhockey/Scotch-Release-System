// Phone dashboard status records (lib/logic/src/phone_status.*).
#include <unity.h>

#include "phone_status.h"

using namespace logic;

static const uint16_t kKit = 0x5C07;

void setUp() {}
void tearDown() {}

static RemoteConfig cfg() {
  RemoteConfig c;
  c.kit = kKit;
  c.receiverCount = 3;
  c.receiverIds[0] = 1;
  c.receiverIds[1] = 2;
  c.receiverIds[2] = 7;
  return c;
}

static proto::Packet status(uint8_t src, proto::RxState st, uint16_t mv, uint8_t flags, int8_t rssiUp,
                            int8_t snrQ) {
  proto::Packet p;
  p.type = proto::Type::Status;
  p.kit = kKit;
  p.src = src;
  p.dst = proto::ADDR_REMOTE;
  p.seq = 1;
  proto::put(p, proto::StatusPayload{st, mv, rssiUp, snrQ, flags, 1, 0});
  return p;
}

static uint16_t u16(const uint8_t *p) { return p[0] | (p[1] << 8); }

void test_summary_idle() {
  RemoteLogic r(cfg(), 0);
  phone::RemoteInfo info;
  info.fwVersion = 3;
  info.batteryMv = 3712;
  info.lowBattery = false;
  info.armSwitchOn = false;
  info.pollPeriodS = 30;
  uint8_t b[phone::RECORD_LEN];
  TEST_ASSERT_EQUAL(phone::RECORD_LEN, phone::encodeSummary(r, info, 125400, b, sizeof b));
  TEST_ASSERT_EQUAL(phone::REC_SUMMARY, b[0]);
  TEST_ASSERT_EQUAL(phone::PHONE_PROTO, b[1]);
  TEST_ASSERT_EQUAL(3, b[2]);
  TEST_ASSERT_EQUAL((uint8_t)Phase::Idle, b[3]);
  TEST_ASSERT_EQUAL(TARGET_ALL, b[4]);
  TEST_ASSERT_EQUAL(3, b[5]);
  TEST_ASSERT_EQUAL(3712, u16(b + 6));
  TEST_ASSERT_EQUAL(125, b[8] | (b[9] << 8) | (b[10] << 16) | (b[11] << 24));
  TEST_ASSERT_EQUAL(0, b[12]);
  TEST_ASSERT_EQUAL(0, b[13]);
  TEST_ASSERT_EQUAL(30, b[14]);
}

void test_summary_flags_and_small_buffer() {
  RemoteLogic r(cfg(), 0);
  phone::RemoteInfo info;
  info.lowBattery = true;
  info.armSwitchOn = true;
  uint8_t b[phone::RECORD_LEN];
  TEST_ASSERT_EQUAL(0, phone::encodeSummary(r, info, 0, b, phone::RECORD_LEN - 1));
  phone::encodeSummary(r, info, 0, b, sizeof b);
  TEST_ASSERT_EQUAL(phone::SUMMARY_LOW_BATTERY | phone::SUMMARY_ARM_SWITCH_ON, b[13]);
}

void test_node_not_heard() {
  RemoteLogic r(cfg(), 0);
  uint8_t b[phone::RECORD_LEN];
  TEST_ASSERT_EQUAL(phone::RECORD_LEN, phone::encodeNode(r, 2, 5000, b, sizeof b));
  TEST_ASSERT_EQUAL(phone::REC_NODE, b[0]);
  TEST_ASSERT_EQUAL(2, b[1]);
  TEST_ASSERT_EQUAL(7, b[2]);
  TEST_ASSERT_EQUAL(0, b[3] & phone::NODE_HEARD);
  TEST_ASSERT_EQUAL(phone::AGE_NEVER, u16(b + 13));
}

void test_node_heard() {
  RemoteLogic r(cfg(), 0);
  proto::Packet ping;
  r.ping(0);
  TEST_ASSERT_TRUE(r.nextTx(0, ping));  // seq 1, which the answer carries
  r.onPacket(status(2, proto::RxState::Armed, 3480, proto::STATUS_FLAG_LOW_BATTERY, -97, -22), -103, 6.25f, 10000);
  uint8_t b[phone::RECORD_LEN];
  TEST_ASSERT_EQUAL(phone::RECORD_LEN, phone::encodeNode(r, 1, 52999, b, sizeof b));
  TEST_ASSERT_EQUAL(2, b[2]);
  TEST_ASSERT_EQUAL(phone::NODE_HEARD | phone::NODE_LOW_BATTERY | phone::NODE_TARGETED, b[3]);
  TEST_ASSERT_EQUAL((uint8_t)proto::RxState::Armed, b[4]);
  TEST_ASSERT_EQUAL((uint8_t)Result::None, b[5]);
  TEST_ASSERT_EQUAL(3480, u16(b + 6));
  TEST_ASSERT_EQUAL(-103, (int16_t)u16(b + 8));
  TEST_ASSERT_EQUAL(25, (int8_t)b[10]);
  TEST_ASSERT_EQUAL(-97, (int8_t)b[11]);
  TEST_ASSERT_EQUAL(-22, (int8_t)b[12]);
  TEST_ASSERT_EQUAL(42, u16(b + 13));
}

void test_node_out_of_range() {
  RemoteLogic r(cfg(), 0);
  uint8_t b[phone::RECORD_LEN];
  TEST_ASSERT_EQUAL(0, phone::encodeNode(r, 3, 0, b, sizeof b));
  TEST_ASSERT_EQUAL(0, phone::encodeNode(r, -1, 0, b, sizeof b));
}

int main(int, char **) {
  UNITY_BEGIN();
  RUN_TEST(test_summary_idle);
  RUN_TEST(test_summary_flags_and_small_buffer);
  RUN_TEST(test_node_not_heard);
  RUN_TEST(test_node_heard);
  RUN_TEST(test_node_out_of_range);
  return UNITY_END();
}
