// Servo receiver board: the pull-out pin's release rules, the pin sensor, the reset
// by USB cable, and what the transmitter makes of it.
#include <string.h>

#include <initializer_list>

#include <unity.h>

#include "board_id.h"
#include "receiver_logic.h"
#include "remote_logic.h"
#include "remote_panel.h"
#include "servo_release.h"

using namespace logic;
using proto::RxState;
using proto::Type;
using Fault = ServoRelease::Fault;
using Pulse = ServoRelease::Pulse;
using Res = ServoRelease::Result;

void setUp() {}
void tearDown() {}

// A box: its supply works, and its pin follows the servo unless it is stuck.
struct Box {
  ServoRelease s;
  uint32_t t = 0;
  bool armed = false;
  uint16_t cell = 4000;
  bool supplyWorks = true, radioSending = false, limiting = false;
  PinPos pin = PinPos::Home;
  int worksOnTry = 1;  // 0: never
  int powerOns = 0;
  bool sawHomePulse = false, sawReleasePulse = false;
  bool wasPowered = false;

  void step() {
    ServoRelease::Inputs in;
    in.nowMs = t;
    in.armed = armed;
    in.cellMv = cell;
    in.supplyMv = s.boostOn() && supplyWorks ? 5060 : 0;
    in.limiting = limiting;
    in.pin = s.wantPin() && !radioSending ? pin : PinPos::Unknown;
    s.update(in);
    if (s.powerOn() && !wasPowered) ++powerOns;
    wasPowered = s.powerOn();
    if (s.powerOn()) {
      // Never powered without the rest already on: it would twitch, or reset the board.
      TEST_ASSERT_TRUE(s.boostOn());
      TEST_ASSERT_TRUE(s.holdOn());
      TEST_ASSERT_TRUE(s.pulse() != Pulse::Off);
      if (s.pulse() == Pulse::Release && worksOnTry && powerOns >= worksOnTry) pin = PinPos::Out;
    }
    sawHomePulse |= s.pulse() == Pulse::Home;
    sawReleasePulse |= s.pulse() == Pulse::Release;
    ++t;
  }
  void run(uint32_t ms) {
    for (uint32_t i = 0; i < ms; ++i) step();
  }
  void checkAllOff() {
    TEST_ASSERT_FALSE(s.holdOn());
    TEST_ASSERT_FALSE(s.boostOn());
    TEST_ASSERT_FALSE(s.powerOn());
    TEST_ASSERT_EQUAL((int)Pulse::Off, (int)s.pulse());
  }
};

// ---- Never by itself ------------------------------------------------------------

void test_nothing_moves_at_power_up_wherever_the_pin_is() {
  for (PinPos p : {PinPos::Home, PinPos::Partly, PinPos::Out, PinPos::NotSet}) {
    Box b;
    b.pin = p;
    b.run(20);
    b.checkAllOff();
    b.run(10000);
    TEST_ASSERT_EQUAL(0, b.powerOns);
    TEST_ASSERT_FALSE(b.sawHomePulse);
  }
}

void test_arming_never_powers_the_servo() {
  Box b;
  b.armed = true;
  b.run(130000);
  TEST_ASSERT_TRUE(b.s.ready());
  TEST_ASSERT_EQUAL(0, b.powerOns);
  TEST_ASSERT_EQUAL((int)Pulse::Off, (int)b.s.pulse());
}

// ---- Arming ---------------------------------------------------------------------

void test_arms_within_a_reply_turnaround_and_turns_the_boost_off_again() {
  Box b;
  b.armed = true;
  b.run(1);
  TEST_ASSERT_FALSE(b.s.ready());
  b.run(proto::TURNAROUND_MS - 2);
  TEST_ASSERT_TRUE(b.s.ready());
  TEST_ASSERT_FALSE(b.s.boostOn());
}

static void refuses(Box &b, Fault why) {
  b.armed = true;
  b.run(1000);
  TEST_ASSERT_FALSE(b.s.ready());
  TEST_ASSERT_EQUAL((int)why, (int)b.s.fault());
  b.checkAllOff();
}

void test_refuses_to_arm_unless_the_pin_is_home() {
  for (PinPos p : {PinPos::Partly, PinPos::Out}) {
    Box b;
    b.pin = p;
    refuses(b, Fault::PinNotHome);
    TEST_ASSERT_TRUE(b.s.pinBlocksArming());
  }
}

void test_refuses_to_arm_before_the_sensor_is_set_up() {
  Box b;
  b.pin = PinPos::NotSet;
  refuses(b, Fault::PinNotSet);
  TEST_ASSERT_TRUE(b.s.pinBlocksArming());
}

void test_refuses_to_arm_on_a_low_cell() {
  Box b;
  b.cell = 3599;
  refuses(b, Fault::LowCell);
  TEST_ASSERT_TRUE(b.s.cellLow());
  Box ok;
  ok.cell = 3600;
  ok.armed = true;
  ok.run(20);
  TEST_ASSERT_TRUE(ok.s.ready());
}

void test_refuses_to_arm_when_the_servo_supply_is_dead() {
  Box b;
  b.supplyWorks = false;
  refuses(b, Fault::Supply);
  TEST_ASSERT_TRUE(b.s.supplyBad());
}

void test_waits_for_the_radio_before_reading_the_pin() {
  Box b;
  b.radioSending = true;
  b.armed = true;
  b.run(300);
  TEST_ASSERT_FALSE(b.s.ready());
  TEST_ASSERT_EQUAL((int)Fault::None, (int)b.s.fault());
  b.radioSending = false;
  b.run(5);
  TEST_ASSERT_TRUE(b.s.ready());
  Box never;
  never.radioSending = true;
  refuses(never, Fault::NoPinReading);
}

void test_a_fault_clears_on_disarm_so_arming_can_be_retried() {
  Box b;
  b.pin = PinPos::Partly;
  b.armed = true;
  b.run(100);
  b.pin = PinPos::Home;  // someone pushed it in
  b.run(100);
  TEST_ASSERT_FALSE(b.s.ready());
  b.armed = false;
  b.run(2);
  b.armed = true;
  b.run(20);
  TEST_ASSERT_TRUE(b.s.ready());
  TEST_ASSERT_FALSE(b.s.pinBlocksArming());
}

void test_disarms_if_the_knob_is_pulled_while_armed() {
  Box b;
  b.armed = true;
  b.run(100);
  b.pin = PinPos::Out;
  b.run(ServoRelease::PIN_PERIOD_MS + 5);
  TEST_ASSERT_FALSE(b.s.ready());
  TEST_ASSERT_EQUAL((int)Fault::PinNotHome, (int)b.s.fault());
}

// ---- Releasing ------------------------------------------------------------------

static Box firing(int worksOnTry) {
  Box b;
  b.worksOnTry = worksOnTry;
  b.armed = true;
  b.run(100);
  b.armed = false;
  b.s.fire();
  return b;
}

void test_release_pulls_the_pin_and_reports_it_out() {
  Box b = firing(1);
  TEST_ASSERT_TRUE(b.s.moving());
  b.run(ServoRelease::OFF_AT_MS - 5);
  TEST_ASSERT_TRUE(b.s.powerOn());
  TEST_ASSERT_EQUAL((int)Pulse::Release, (int)b.s.pulse());
  b.run(100);
  TEST_ASSERT_FALSE(b.s.moving());
  TEST_ASSERT_EQUAL((int)Res::PinOut, (int)b.s.result());
  TEST_ASSERT_EQUAL(1, b.s.tries());
  b.checkAllOff();
}

void test_release_leaves_the_arm_there() {
  Box b = firing(1);
  b.run(60000);
  TEST_ASSERT_FALSE(b.sawHomePulse);
  TEST_ASSERT_EQUAL(1, b.powerOns);
  b.checkAllOff();
}

void test_release_tries_again_without_going_home_first() {
  Box b = firing(2);
  b.run(5000);
  TEST_ASSERT_EQUAL((int)Res::PinOut, (int)b.s.result());
  TEST_ASSERT_EQUAL(2, b.s.tries());
  TEST_ASSERT_FALSE(b.sawHomePulse);
}

void test_a_pin_that_does_not_move_is_a_failed_release() {
  Box b = firing(0);
  b.run(5000);
  TEST_ASSERT_EQUAL((int)Res::Failed, (int)b.s.result());
  TEST_ASSERT_EQUAL(ServoRelease::MAX_TRIES, b.powerOns);
  TEST_ASSERT_FALSE(b.sawHomePulse);
  b.checkAllOff();
}

void test_a_pin_partly_out_is_a_failed_release() {
  Box b = firing(0);
  b.pin = PinPos::Partly;
  b.run(5000);
  TEST_ASSERT_EQUAL((int)Res::Failed, (int)b.s.result());
}

void test_a_dead_sensor_is_a_failed_release() {
  Box b = firing(1);
  b.radioSending = true;  // no readings at all
  b.run(5000);
  TEST_ASSERT_EQUAL((int)Res::Failed, (int)b.s.result());
}

void test_a_failed_release_can_be_armed_and_fired_again() {
  Box b = firing(0);
  b.pin = PinPos::Partly;
  b.run(5000);
  TEST_ASSERT_FALSE(b.s.pinBlocksArming());
  b.armed = true;
  b.run(2000);
  TEST_ASSERT_TRUE(b.s.ready());
  b.armed = false;
  b.worksOnTry = 1;
  b.s.fire();
  b.run(5000);
  TEST_ASSERT_EQUAL((int)Res::PinOut, (int)b.s.result());
  b.armed = true;  // and now it is out: a box that has released can't arm
  b.run(100);
  TEST_ASSERT_FALSE(b.s.ready());
}

void test_fire_goes_ahead_after_a_late_fault() {
  Box b;
  b.armed = true;
  b.run(100);
  b.pin = PinPos::Partly;
  b.run(1100);
  TEST_ASSERT_FALSE(b.s.ready());
  b.armed = false;
  b.s.fire();
  b.run(1000);
  TEST_ASSERT_EQUAL((int)Res::PinOut, (int)b.s.result());
}

void test_a_servo_at_its_current_limit_is_noted() {
  Box b = firing(0);
  b.limiting = true;
  b.run(5000);
  TEST_ASSERT_TRUE(b.s.limited());
  TEST_ASSERT_EQUAL((int)Res::Failed, (int)b.s.result());
}

void test_release_timing_survives_millis_wrap() {
  Box b;
  b.t = 0xFFFFFF00u;
  b.armed = true;
  b.run(100);
  b.armed = false;
  b.s.fire();
  b.run(1000);
  TEST_ASSERT_EQUAL((int)Res::PinOut, (int)b.s.result());
  TEST_ASSERT_EQUAL(1, b.powerOns);
}

// ---- Going home -----------------------------------------------------------------

void test_goes_home_only_when_asked_and_then_can_arm() {
  Box b = firing(1);
  b.run(2000);
  TEST_ASSERT_TRUE(b.s.goHome());
  b.run(2000);
  TEST_ASSERT_TRUE(b.sawHomePulse);
  TEST_ASSERT_EQUAL(2, b.powerOns);
  b.checkAllOff();
  b.pin = PinPos::Home;  // the person turns the knob back
  b.armed = true;
  b.run(20);
  TEST_ASSERT_TRUE(b.s.ready());
}

void test_will_not_go_home_while_armed_or_releasing() {
  Box b;
  b.armed = true;
  b.run(100);
  TEST_ASSERT_FALSE(b.s.goHome());
  b.armed = false;
  b.s.fire();
  TEST_ASSERT_FALSE(b.s.goHome());
  b.run(100);
  TEST_ASSERT_FALSE(b.s.goHome());
  b.run(5000);
  TEST_ASSERT_FALSE(b.sawHomePulse);
}

void test_look_updates_the_pin_without_arming() {
  Box b;
  b.pin = PinPos::Partly;
  b.run(10);
  TEST_ASSERT_FALSE(b.s.pinBlocksArming());  // not looked yet
  b.s.look();
  b.run(3);
  TEST_ASSERT_TRUE(b.s.pinBlocksArming());
  TEST_ASSERT_FALSE(b.s.wantPin());
  b.checkAllOff();
}

// ---- Pin sensor -----------------------------------------------------------------

void test_pin_position_from_this_units_own_readings() {
  for (PinLevels l : {PinLevels{2250, 1650}, PinLevels{1050, 1650}}) {  // either way round
    int span = (int)l.homeMv - l.outMv;
    auto at = [&](int percent) { return classifyPin(l.outMv + span * percent / 100, l); };
    TEST_ASSERT_EQUAL((int)PinPos::Home, (int)at(100));
    TEST_ASSERT_EQUAL((int)PinPos::Home, (int)at(81));
    TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)at(79));
    TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)at(121));
    TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)at(6));
    TEST_ASSERT_EQUAL((int)PinPos::Out, (int)at(4));
    TEST_ASSERT_EQUAL((int)PinPos::Out, (int)at(-4));
    TEST_ASSERT_EQUAL((int)PinPos::Out, (int)at(-14));  // past the stored out reading: drift, or a longer pull
    TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)at(-16));
  }
}

void test_a_dead_sensor_reads_neither_home_nor_out() {
  PinLevels l{2250, 1650};
  TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)classifyPin(0, l));
  TEST_ASSERT_EQUAL((int)PinPos::Partly, (int)classifyPin(3300, l));
}

void test_a_magnet_that_makes_no_difference_is_not_accepted() {
  TEST_ASSERT_FALSE(PinLevels().valid());
  TEST_ASSERT_FALSE((PinLevels{1700, 1650}).valid());
  TEST_ASSERT_FALSE((PinLevels{1850, 0}).valid());  // never set
  TEST_ASSERT_TRUE((PinLevels{1850, 1650}).valid());
  TEST_ASSERT_EQUAL((int)PinPos::NotSet, (int)classifyPin(1700, PinLevels{1700, 1650}));
}

void test_servo_angles_are_checked() {
  TEST_ASSERT_TRUE(ServoAngles().valid());
  ServoAngles a;
  a.homeUs = 2333;
  a.releaseUs = 667;  // the servo may be mounted the other way
  TEST_ASSERT_TRUE(a.valid());
  a.releaseUs = 499;
  TEST_ASSERT_FALSE(a.valid());
  a.releaseUs = 2300;
  TEST_ASSERT_FALSE(a.valid());
}

// ---- USB cable plugged in twice ---------------------------------------------------

static int usbRun(UsbTwice &u, uint32_t &t, bool usb, uint32_t ms) {
  int n = 0;
  for (uint32_t i = 0; i < ms; ++i) n += u.update(usb, t++);
  return n;
}

void test_usb_twice_within_five_seconds() {
  UsbTwice u;
  uint32_t t = 0;
  TEST_ASSERT_EQUAL(0, usbRun(u, t, false, 1000));
  TEST_ASSERT_EQUAL(0, usbRun(u, t, true, 1500));
  TEST_ASSERT_EQUAL(0, usbRun(u, t, false, 1500));
  TEST_ASSERT_EQUAL(1, usbRun(u, t, true, 60000));
}

void test_usb_normal_charging_does_nothing() {
  UsbTwice u;
  uint32_t t = 0;
  usbRun(u, t, false, 1000);
  TEST_ASSERT_EQUAL(0, usbRun(u, t, true, 3600000));
  TEST_ASSERT_EQUAL(0, usbRun(u, t, false, 1000));
  TEST_ASSERT_EQUAL(0, usbRun(u, t, true, 60000));  // the first plug-in was an hour ago
}

void test_usb_at_power_up_does_not_count() {
  UsbTwice u;
  uint32_t t = 0;
  TEST_ASSERT_EQUAL(0, usbRun(u, t, true, 1000));  // switched on by the cable
  TEST_ASSERT_EQUAL(0, usbRun(u, t, false, 500));
  TEST_ASSERT_EQUAL(0, usbRun(u, t, true, 5000));
}

void test_usb_contact_bounce_is_one_plug_in() {
  UsbTwice u;
  uint32_t t = 0;
  int n = usbRun(u, t, false, 1000);
  for (int i = 0; i < 10; ++i) n += usbRun(u, t, true, 40) + usbRun(u, t, false, 40);
  n += usbRun(u, t, true, 10000);
  TEST_ASSERT_EQUAL(0, n);
}

// ---- With the receiver's state machine and the transmitter ------------------------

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

void test_receiver_does_not_claim_a_release_that_failed() {
  ReceiverLogic r(rcfg(), 0);
  r.onPacket(cmd(Type::Arm, 1), RxInfo(0, -90, 7, 4000));
  proto::Packet f = cmd(Type::Fire, 2);
  proto::put(f, proto::FirePayload{7, 1000});
  r.onPacket(f, RxInfo(100, -90, 7, 4000));
  TEST_ASSERT_TRUE(r.tick(1100));
  r.releaseFailed();
  proto::StatusPayload s{};
  TEST_ASSERT_TRUE(proto::get(r.onPacket(cmd(Type::Ping, 3), RxInfo(4000, -90, 7, 4000)).packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.state);
  // A late copy of the same FIRE neither reports it nor tries again.
  f.seq = 4;
  TEST_ASSERT_FALSE(r.onPacket(f, RxInfo(5000, -90, 7, 4000)).valid);
  TEST_ASSERT_FALSE(r.releaseScheduled());
  r.onPacket(cmd(Type::Arm, 5), RxInfo(6000, -90, 7, 4000));
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)r.state());
}

// One transmitter and one servo receiver, a millisecond at a time. The receiver
// is deaf while its servo moves, as in src/receiver/main.cpp.
static Result releaseOverRadio(int worksOnTry) {
  RemoteConfig c;
  c.kit = kKit;
  c.receiverIds[0] = 1;
  c.receiverCount = 1;
  RemoteLogic m(c, 0);
  ReceiverLogic r(rcfg(), 0);
  Box b;
  b.worksOnTry = worksOnTry;
  m.armSwitch(false, 0);
  m.armSwitch(true, 0);
  Reply reply;
  proto::Packet air;
  bool onAir = false, releasing = false, pressed = false;
  uint32_t airEnd = 0;
  for (uint32_t t = 0; t < 30000 && m.phase() != Phase::Done; ++t) {
    proto::Packet p;
    if (m.nextTx(t, p)) {
      air = p;
      onAir = true;
      airEnd = t + c.air.longest;
    }
    if (onAir && t == airEnd) {
      onAir = false;
      if (!releasing) {
        RxInfo i(t, -90, 7, 4000);
        i.charged = b.s.ready();
        Reply q = r.onPacket(air, i);
        if (q.valid) reply = q;
      }
    }
    if (m.fireAllowed(t) && !pressed) pressed = m.fireButton(t);
    if (r.tick(t)) {
      b.s.fire();
      releasing = true;
    }
    b.armed = r.state() == RxState::Armed;
    b.step();
    if (releasing && !b.s.moving()) {
      releasing = false;
      if (b.s.result() != Res::PinOut)
        r.releaseFailed();
      else if (b.s.tries() == 1)
        reply = r.fired(t, 4000, 3500);
    }
    if (reply.valid && !releasing && reached(t, reply.sendAtMs + c.air.longest)) {
      r.refresh(reply, t, b.s.ready(), 0);
      m.onPacket(reply.packet, -90, 5, t);
      reply.valid = false;
    }
  }
  TEST_ASSERT_TRUE(pressed);
  TEST_ASSERT_EQUAL((int)Phase::Done, (int)m.phase());
  if (worksOnTry == 1) TEST_ASSERT_EQUAL(0, m.row(1)->attempts);  // nobody had to ask
  return m.row(1)->result;
}

void test_transmitter_shows_fired_failed_and_late_releases() {
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)releaseOverRadio(1));
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)releaseOverRadio(2));
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)releaseOverRadio(3));
  TEST_ASSERT_EQUAL((int)Result::Failed, (int)releaseOverRadio(0));
}

void test_transmitter_waits_for_the_servo_before_asking() {
  TEST_ASSERT_TRUE(RemoteConfig().pulseMs >= ServoRelease::LOOK_LIMIT_MS);
}

void test_transmitter_says_fix_pin() {
  RemoteConfig c;
  c.kit = kKit;
  RemoteLogic m(c, 0);
  proto::Packet p;
  m.ping(0);
  TEST_ASSERT_TRUE(m.nextTx(0, p));
  p.type = Type::Status;
  p.src = 1;
  p.dst = proto::ADDR_REMOTE;
  proto::StatusPayload s{};
  s.flags = proto::STATUS_FLAG_PIN_NOT_HOME;
  proto::put(p, s);
  m.onPacket(p, -90, 5, 0);
  TEST_ASSERT_EQUAL_STRING("FIX PIN", rowWord(*m.row(1)));
  m.row(1)->result = Result::Pending;  // still arming: why it's waiting matters more
  ScreenText screen;
  buildScreen(m, PanelInfo(), 0, screen);
  TEST_ASSERT_EQUAL_STRING("S1 FIX PIN", screen.rows[0].main);
  m.row(1)->result = Result::None;
  int order[2];
  m.row(2)->lowBattery = m.row(2)->heard = true;
  TEST_ASSERT_EQUAL(2, m.attentionOrder(order, 2));
  TEST_ASSERT_EQUAL(0, order[0]);
  m.row(1)->state = RxState::Released;  // out because it released: nothing to check
  TEST_ASSERT_EQUAL_STRING("FIRED", rowWord(*m.row(1)));
}

// ---- Which receiver board? --------------------------------------------------------

void test_the_two_receiver_boards_are_told_apart_by_gpio17() {
  // Pulled up inside the ESP32: 10k to ground on the servo board, open on the other.
  TEST_ASSERT_EQUAL((int)BoardKind::ReceiverServo, (int)identifyBoard(0x17, false, false, false));
  TEST_ASSERT_EQUAL((int)BoardKind::Receiver, (int)identifyBoard(0x17, false, false, true));
  TEST_ASSERT_EQUAL((int)BoardKind::Transmitter, (int)identifyBoard(0x17, true, false, false));
  TEST_ASSERT_EQUAL((int)BoardKind::Heltec, (int)identifyBoard(0x18, false, false, false));
  TEST_ASSERT_TRUE(strcmp(boardName(BoardKind::Receiver), boardName(BoardKind::ReceiverServo)) != 0);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_nothing_moves_at_power_up_wherever_the_pin_is);
  RUN_TEST(test_arming_never_powers_the_servo);
  RUN_TEST(test_arms_within_a_reply_turnaround_and_turns_the_boost_off_again);
  RUN_TEST(test_refuses_to_arm_unless_the_pin_is_home);
  RUN_TEST(test_refuses_to_arm_before_the_sensor_is_set_up);
  RUN_TEST(test_refuses_to_arm_on_a_low_cell);
  RUN_TEST(test_refuses_to_arm_when_the_servo_supply_is_dead);
  RUN_TEST(test_waits_for_the_radio_before_reading_the_pin);
  RUN_TEST(test_a_fault_clears_on_disarm_so_arming_can_be_retried);
  RUN_TEST(test_disarms_if_the_knob_is_pulled_while_armed);
  RUN_TEST(test_release_pulls_the_pin_and_reports_it_out);
  RUN_TEST(test_release_leaves_the_arm_there);
  RUN_TEST(test_release_tries_again_without_going_home_first);
  RUN_TEST(test_a_pin_that_does_not_move_is_a_failed_release);
  RUN_TEST(test_a_pin_partly_out_is_a_failed_release);
  RUN_TEST(test_a_dead_sensor_is_a_failed_release);
  RUN_TEST(test_a_failed_release_can_be_armed_and_fired_again);
  RUN_TEST(test_fire_goes_ahead_after_a_late_fault);
  RUN_TEST(test_a_servo_at_its_current_limit_is_noted);
  RUN_TEST(test_release_timing_survives_millis_wrap);
  RUN_TEST(test_goes_home_only_when_asked_and_then_can_arm);
  RUN_TEST(test_will_not_go_home_while_armed_or_releasing);
  RUN_TEST(test_look_updates_the_pin_without_arming);
  RUN_TEST(test_pin_position_from_this_units_own_readings);
  RUN_TEST(test_a_dead_sensor_reads_neither_home_nor_out);
  RUN_TEST(test_a_magnet_that_makes_no_difference_is_not_accepted);
  RUN_TEST(test_servo_angles_are_checked);
  RUN_TEST(test_usb_twice_within_five_seconds);
  RUN_TEST(test_usb_normal_charging_does_nothing);
  RUN_TEST(test_usb_at_power_up_does_not_count);
  RUN_TEST(test_usb_contact_bounce_is_one_plug_in);
  RUN_TEST(test_receiver_does_not_claim_a_release_that_failed);
  RUN_TEST(test_transmitter_shows_fired_failed_and_late_releases);
  RUN_TEST(test_transmitter_waits_for_the_servo_before_asking);
  RUN_TEST(test_transmitter_says_fix_pin);
  RUN_TEST(test_the_two_receiver_boards_are_told_apart_by_gpio17);
  return UNITY_END();
}
