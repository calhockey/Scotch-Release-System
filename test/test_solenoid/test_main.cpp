// Receiver board: the 20 V solenoid supply rules and the wrong-board check.
#include <unity.h>

#include "board_id.h"
#include "receiver_logic.h"
#include "remote_logic.h"
#include "solenoid_supply.h"

using namespace logic;
using proto::RxState;
using proto::Type;
using Fault = SolenoidSupply::Fault;

void setUp() {}
void tearDown() {}

// ---- Solenoid supply ----------------------------------------------------------

void test_supply_off_until_armed() {
  SolenoidSupply s;
  s.update(false, 0, 0);
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_FALSE(s.ready());
  s.update(true, 0, 10);
  TEST_ASSERT_TRUE(s.boostOn());
  TEST_ASSERT_FALSE(s.ready());
}

void test_supply_ready_only_at_firing_voltage() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 17500, 300);
  TEST_ASSERT_FALSE(s.ready());
  s.update(true, 17600, 310);
  TEST_ASSERT_TRUE(s.ready());
}

void test_supply_that_does_not_charge_in_a_second_is_a_fault() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 5000, 999);  // a shorted coil holds it near 5 V
  TEST_ASSERT_TRUE(s.boostOn());
  s.update(true, 5000, 1000);
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_EQUAL((int)Fault::NoCharge, (int)s.fault());
  s.update(true, 18000, 1100);  // stays off until disarmed
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_FALSE(s.ready());
}

void test_supply_cuts_out_above_23_volts() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 19700, 400);
  s.update(true, 23001, 410);
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_EQUAL((int)Fault::OverVoltage, (int)s.fault());
  s.update(true, 18000, 500);
  TEST_ASSERT_FALSE(s.boostOn());
}

void test_supply_fault_clears_on_disarm_so_arming_can_be_retried() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 0, 1000);
  s.update(false, 0, 1010);
  TEST_ASSERT_EQUAL((int)Fault::None, (int)s.fault());
  s.update(true, 0, 1020);
  TEST_ASSERT_TRUE(s.boostOn());
}

void test_supply_pauses_the_boost_between_top_ups() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 17600, 300);
  s.update(true, 19600, 499);
  TEST_ASSERT_TRUE(s.boostOn());  // 200 ms after ready: full
  s.update(true, 19700, 500);
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_TRUE(s.ready());
  s.update(true, 18200, 1290);
  TEST_ASSERT_FALSE(s.boostOn());
  s.update(true, 18199, 1300);  // sagged: top up
  TEST_ASSERT_TRUE(s.boostOn());
  TEST_ASSERT_TRUE(s.ready());
  s.update(true, 19700, 1500);
  TEST_ASSERT_FALSE(s.boostOn());
}

void test_supply_that_cannot_be_topped_up_is_a_fault() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 17600, 300);
  s.update(true, 19700, 500);
  s.update(true, 18100, 1300);
  s.update(true, 17000, 1400);  // boost on, still sinking
  TEST_ASSERT_FALSE(s.ready());
  s.update(true, 15000, 2400);
  TEST_ASSERT_EQUAL((int)Fault::NoCharge, (int)s.fault());
}

void test_supply_disarm_turns_it_off_but_not_safe_until_empty() {
  SolenoidSupply s;
  s.update(true, 0, 0);
  s.update(true, 19700, 400);
  s.update(false, 19700, 410);
  TEST_ASSERT_FALSE(s.boostOn());
  TEST_ASSERT_FALSE(s.ready());
  TEST_ASSERT_FALSE(s.empty());
  s.update(false, 1600, 25000);
  TEST_ASSERT_FALSE(s.empty());
  s.update(false, 1499, 26000);
  TEST_ASSERT_TRUE(s.empty());
}

void test_supply_timing_survives_millis_wrap() {
  SolenoidSupply s;
  uint32_t t0 = 0xFFFFFF00u;
  s.update(true, 0, t0);
  s.update(true, 0, t0 + 999);
  TEST_ASSERT_TRUE(s.boostOn());
  s.update(true, 0, t0 + 1000);
  TEST_ASSERT_EQUAL((int)Fault::NoCharge, (int)s.fault());
}

// ---- Receiver state machine with a supply that takes time to charge -------------

static const uint16_t kKit = 0x5C07;

static ReceiverConfig rcfg() {
  ReceiverConfig c;
  c.id = 1;
  c.kit = kKit;
  return c;
}

static proto::Packet cmd(Type t, uint32_t seq) {
  proto::Packet p;
  p.type = t;
  p.kit = kKit;
  p.src = proto::ADDR_REMOTE;
  p.dst = proto::ADDR_ALL;
  p.seq = seq;
  return p;
}

static proto::Packet fire(uint32_t seq, uint16_t countdown) {
  proto::Packet p = cmd(Type::Fire, seq);
  proto::put(p, proto::FirePayload{7, countdown});
  return p;
}

static RxInfo at(uint32_t t, bool charged, uint8_t flags = 0) {
  RxInfo i{t, -90, 7.5f, 4000};
  i.charged = charged;
  i.flags = flags;
  return i;
}

static proto::StatusPayload statusOf(const Reply &r) {
  proto::StatusPayload s{};
  TEST_ASSERT_TRUE(r.valid);
  TEST_ASSERT_TRUE(proto::get(r.packet, s));
  return s;
}

void test_receiver_says_armed_only_once_charged() {
  ReceiverLogic r(rcfg(), 0);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)statusOf(r.onPacket(cmd(Type::Arm, 1), at(0, false))).state);
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)r.state());  // charging has started
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)statusOf(r.onPacket(cmd(Type::Arm, 2), at(800, true))).state);
}

void test_receiver_refuses_fire_until_charged() {
  ReceiverLogic r(rcfg(), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0, false));
  r.onPacket(fire(2, 3000), at(100, false));
  TEST_ASSERT_FALSE(r.releaseScheduled());
  r.onPacket(fire(3, 2600), at(500, true));  // a later copy of the same command
  TEST_ASSERT_TRUE(r.releaseScheduled());
  TEST_ASSERT_TRUE(r.tick(3100));
}

void test_receiver_disarms_on_supply_fault() {
  ReceiverLogic r(rcfg(), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0, false));
  r.supplyFault();
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
}

void test_accepted_fire_outlives_a_supply_fault() {
  // The capacitor is already charged, and the other units release at that instant.
  ReceiverLogic r(rcfg(), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0, true));
  r.onPacket(fire(2, 1000), at(100, true));
  r.supplyFault();
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)r.state());
  TEST_ASSERT_TRUE(r.tick(1100));
}

void test_status_carries_the_supply_flags() {
  ReceiverLogic r(rcfg(), 0);
  RxInfo i = at(0, false, proto::STATUS_FLAG_SUPPLY_FAULT | proto::STATUS_FLAG_CAP_LIVE);
  i.batteryMv = 3400;
  TEST_ASSERT_EQUAL(proto::STATUS_FLAG_SUPPLY_FAULT | proto::STATUS_FLAG_CAP_LIVE | proto::STATUS_FLAG_LOW_BATTERY,
                    statusOf(r.onPacket(cmd(Type::Ping, 1), i)).flags);
}

void test_transmitter_retries_arm_until_the_receiver_has_charged() {
  RemoteConfig c;
  c.kit = kKit;
  c.receiverIds[0] = 1;
  c.receiverCount = 1;
  RemoteLogic m(c, 0);
  ReceiverLogic r(rcfg(), 0);
  m.armSwitch(false, 0);
  m.armSwitch(true, 0);
  Reply pending;
  for (uint32_t t = 0; t < 6000; ++t) {
    proto::Packet p;
    if (m.nextTx(t, p)) pending = r.onPacket(p, at(t + 260, t >= 700));  // charged after 0.7 s
    if (pending.valid && reached(t, pending.sendAtMs + 260)) {
      m.onPacket(pending.packet, -90, 5, t);
      pending.valid = false;
    }
  }
  TEST_ASSERT_EQUAL((int)Result::Armed, (int)m.row(1)->result);
  TEST_ASSERT_TRUE(m.fireAllowed(6000));
}

void test_transmitter_shows_supply_fault_and_live_capacitor() {
  RemoteConfig c;
  c.kit = kKit;
  RemoteLogic m(c, 0);
  proto::Packet p;
  m.ping(0);
  TEST_ASSERT_TRUE(m.nextTx(0, p));  // p.seq is now the one a reply carries
  p.type = Type::Status;
  p.kit = kKit;
  p.src = 1;
  p.dst = proto::ADDR_REMOTE;
  proto::StatusPayload s{};
  s.flags = proto::STATUS_FLAG_SUPPLY_FAULT | proto::STATUS_FLAG_CAP_LIVE;
  proto::put(p, s);
  m.onPacket(p, -90, 5, 0);
  TEST_ASSERT_TRUE(m.row(1)->supplyFault);
  TEST_ASSERT_TRUE(m.row(1)->capLive);
  s.flags = 0;
  proto::put(p, s);
  m.onPacket(p, -90, 5, 10);
  TEST_ASSERT_FALSE(m.row(1)->supplyFault);
  TEST_ASSERT_FALSE(m.row(1)->capLive);
}

void test_transmitter_screen_word_for_a_row() {
  ReceiverRow r;
  TEST_ASSERT_EQUAL_STRING("HOLDING", rowWord(r));
  r.capLive = true;  // disarmed, but still able to hurt or fire
  TEST_ASSERT_EQUAL_STRING("LIVE", rowWord(r));
  r.state = RxState::Released;  // where it dropped matters more than what is left in it
  TEST_ASSERT_EQUAL_STRING("FIRED", rowWord(r));
  r.state = RxState::Armed;
  r.result = Result::Armed;
  TEST_ASSERT_EQUAL_STRING("ARMED", rowWord(r));
  r.supplyFault = true;
  TEST_ASSERT_EQUAL_STRING("FAULT", rowWord(r));
}

// ---- Which board is this? -------------------------------------------------------

void test_board_identified_from_flash_and_pull_resistors() {
  // JEDEC capacity code: 0x18 = 16 MB (Heltec), 0x17 = 8 MB (custom boards).
  TEST_ASSERT_EQUAL((int)BoardKind::Heltec, (int)identifyBoard(0x18, false, false, true));
  TEST_ASSERT_EQUAL((int)BoardKind::Heltec, (int)identifyBoard(0x18, true, true, true));
  // Transmitter: 10k pull-ups on GPIO4 and GPIO6, either may be closed to GND.
  TEST_ASSERT_EQUAL((int)BoardKind::Transmitter, (int)identifyBoard(0x17, true, true, true));
  TEST_ASSERT_EQUAL((int)BoardKind::Transmitter, (int)identifyBoard(0x17, false, true, true));
  TEST_ASSERT_EQUAL((int)BoardKind::Transmitter, (int)identifyBoard(0x17, true, false, true));
  // Receiver: 100k pull-downs on both.
  TEST_ASSERT_EQUAL((int)BoardKind::Receiver, (int)identifyBoard(0x17, false, false, true));
}

void test_unknown_flash_size_is_no_known_board() {
  TEST_ASSERT_EQUAL((int)BoardKind::Unknown, (int)identifyBoard(0x16, true, true, true));
  TEST_ASSERT_EQUAL((int)BoardKind::Unknown, (int)identifyBoard(0x00, false, false, true));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_supply_off_until_armed);
  RUN_TEST(test_supply_ready_only_at_firing_voltage);
  RUN_TEST(test_supply_that_does_not_charge_in_a_second_is_a_fault);
  RUN_TEST(test_supply_cuts_out_above_23_volts);
  RUN_TEST(test_supply_fault_clears_on_disarm_so_arming_can_be_retried);
  RUN_TEST(test_supply_pauses_the_boost_between_top_ups);
  RUN_TEST(test_supply_that_cannot_be_topped_up_is_a_fault);
  RUN_TEST(test_supply_disarm_turns_it_off_but_not_safe_until_empty);
  RUN_TEST(test_supply_timing_survives_millis_wrap);
  RUN_TEST(test_receiver_says_armed_only_once_charged);
  RUN_TEST(test_receiver_refuses_fire_until_charged);
  RUN_TEST(test_receiver_disarms_on_supply_fault);
  RUN_TEST(test_accepted_fire_outlives_a_supply_fault);
  RUN_TEST(test_status_carries_the_supply_flags);
  RUN_TEST(test_transmitter_retries_arm_until_the_receiver_has_charged);
  RUN_TEST(test_transmitter_shows_supply_fault_and_live_capacitor);
  RUN_TEST(test_transmitter_screen_word_for_a_row);
  RUN_TEST(test_board_identified_from_flash_and_pull_resistors);
  RUN_TEST(test_unknown_flash_size_is_no_known_board);
  return UNITY_END();
}
