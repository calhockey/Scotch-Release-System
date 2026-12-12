#include <stdio.h>
#include <string.h>
#include <unity.h>

#include "packet.h"
#include "sha256.h"

using namespace proto;

static const Key kKey = {{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16}};
static const uint16_t kKit = 0xBEEF;

void setUp() {}
void tearDown() {}

static void hex(const uint8_t *d, size_t n, char *out) {
  for (size_t i = 0; i < n; ++i) snprintf(out + 2 * i, 3, "%02x", d[i]);
}

void test_sha256_abc() {
  Sha256 s;
  s.update((const uint8_t *)"abc", 3);
  uint8_t out[32];
  s.finish(out);
  char h[65];
  hex(out, 32, h);
  TEST_ASSERT_EQUAL_STRING("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", h);
}

void test_sha256_two_blocks() {
  const char *m = "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq";
  Sha256 s;
  s.update((const uint8_t *)m, strlen(m));
  uint8_t out[32];
  s.finish(out);
  char h[65];
  hex(out, 32, h);
  TEST_ASSERT_EQUAL_STRING("248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1", h);
}

void test_hmac_rfc4231_case2() {
  uint8_t out[32];
  const char *msg = "what do ya want for nothing?";
  hmacSha256((const uint8_t *)"Jefe", 4, (const uint8_t *)msg, strlen(msg), out);
  char h[65];
  hex(out, 32, h);
  TEST_ASSERT_EQUAL_STRING("5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843", h);
}

static Packet firePacket() {
  Packet p;
  p.type = Type::Fire;
  p.kit = kKit;
  p.src = ADDR_REMOTE;
  p.dst = ADDR_ALL;
  p.seq = 1234567;
  put(p, FirePayload{1234567, 2750});
  return p;
}

void test_roundtrip() {
  uint8_t buf[MAX_PACKET];
  size_t n = encode(firePacket(), kKey, buf, sizeof buf);
  TEST_ASSERT_EQUAL(HEADER_LEN + 6 + TAG_LEN, n);
  Packet q;
  TEST_ASSERT_EQUAL((int)DecodeError::Ok, (int)decode(buf, n, kKit, kKey, q));
  TEST_ASSERT_EQUAL((int)Type::Fire, (int)q.type);
  TEST_ASSERT_EQUAL(ADDR_ALL, q.dst);
  TEST_ASSERT_EQUAL_UINT32(1234567, q.seq);
  FirePayload f;
  TEST_ASSERT_TRUE(get(q, f));
  TEST_ASSERT_EQUAL_UINT32(1234567, f.fireId);
  TEST_ASSERT_EQUAL_UINT16(2750, f.countdownMs);
}

void test_status_roundtrip() {
  Packet p;
  p.type = Type::Status;
  put(p, StatusPayload{RxState::Armed, 3987, -97, -22, STATUS_FLAG_LOW_BATTERY, 3, 28});
  StatusPayload s;
  TEST_ASSERT_TRUE(get(p, s));
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)s.state);
  TEST_ASSERT_EQUAL_UINT16(3987, s.batteryMv);
  TEST_ASSERT_EQUAL_INT8(-97, s.rssi);
  TEST_ASSERT_EQUAL_INT8(-22, s.snrQuarterDb);
  TEST_ASSERT_EQUAL_UINT8(28, s.armSecondsLeft);
  TEST_ASSERT_EQUAL(26, (int)(HEADER_LEN + p.payloadLen + TAG_LEN));
}

void test_wrong_key_rejected() {
  uint8_t buf[MAX_PACKET];
  size_t n = encode(firePacket(), kKey, buf, sizeof buf);
  Key other = kKey;
  other.bytes[0] ^= 1;
  Packet q;
  TEST_ASSERT_EQUAL((int)DecodeError::BadTag, (int)decode(buf, n, kKit, other, q));
}

void test_wrong_kit_rejected() {
  uint8_t buf[MAX_PACKET];
  size_t n = encode(firePacket(), kKey, buf, sizeof buf);
  Packet q;
  TEST_ASSERT_EQUAL((int)DecodeError::WrongKit, (int)decode(buf, n, kKit + 1, kKey, q));
}

void test_any_flipped_bit_rejected() {
  uint8_t buf[MAX_PACKET];
  size_t n = encode(firePacket(), kKey, buf, sizeof buf);
  for (size_t i = 0; i < n; ++i) {
    for (int bit = 0; bit < 8; ++bit) {
      uint8_t copy[MAX_PACKET];
      memcpy(copy, buf, n);
      copy[i] ^= (1 << bit);
      Packet q;
      TEST_ASSERT_NOT_EQUAL((int)DecodeError::Ok, (int)decode(copy, n, kKit, kKey, q));
    }
  }
}

void test_bad_lengths_rejected() {
  uint8_t buf[MAX_PACKET + 4] = {0};
  size_t n = encode(firePacket(), kKey, buf, sizeof buf);
  Packet q;
  TEST_ASSERT_EQUAL((int)DecodeError::BadLength, (int)decode(buf, HEADER_LEN + TAG_LEN - 1, kKit, kKey, q));
  TEST_ASSERT_EQUAL((int)DecodeError::BadLength, (int)decode(buf, MAX_PACKET + 1, kKit, kKey, q));
  TEST_ASSERT_NOT_EQUAL((int)DecodeError::Ok, (int)decode(buf, n - 1, kKit, kKey, q));
}

void test_replay_guard() {
  ReplayGuard g(100);
  TEST_ASSERT_FALSE(g.accept(100));
  TEST_ASSERT_FALSE(g.accept(5));
  TEST_ASSERT_TRUE(g.accept(101));
  TEST_ASSERT_FALSE(g.accept(101));
  TEST_ASSERT_TRUE(g.accept(500));
  TEST_ASSERT_FALSE(g.accept(499));
  TEST_ASSERT_EQUAL_UINT32(500, g.last());
}

void test_airtime() {
  // Semtech calculator: 10 bytes, SF7, 125 kHz, 4/5, preamble 8 -> 41.2 ms
  TEST_ASSERT_EQUAL_UINT32(42, airtimeMs(10, 7, 125000, 5, 8));
  // 26-byte STATUS at the design's SF9 settings: about 250 ms
  uint32_t t = airtimeMs(26, 9, 125000, 5, 16);
  TEST_ASSERT_TRUE(t > 200 && t < 300);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_sha256_abc);
  RUN_TEST(test_sha256_two_blocks);
  RUN_TEST(test_hmac_rfc4231_case2);
  RUN_TEST(test_roundtrip);
  RUN_TEST(test_status_roundtrip);
  RUN_TEST(test_wrong_key_rejected);
  RUN_TEST(test_wrong_kit_rejected);
  RUN_TEST(test_any_flipped_bit_rejected);
  RUN_TEST(test_bad_lengths_rejected);
  RUN_TEST(test_replay_guard);
  RUN_TEST(test_airtime);
  return UNITY_END();
}
