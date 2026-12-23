// The custom transmitter board's screen, lights, FIRE button and battery cutoff,
// and a simulated line that checks the screen never refreshes while the radio is in use.
#include <string.h>
#include <unity.h>

#include <memory>
#include <vector>

#include "receiver_logic.h"
#include "remote_panel.h"

using namespace logic;
using proto::Packet;
using proto::RxState;
using proto::Type;
using Event = FireControl::Event;

static const uint16_t kKit = 0x5C07;

void setUp() {}
void tearDown() {}

static RemoteConfig config(int n) {
  RemoteConfig c;
  c.kit = kKit;
  c.receiverCount = n;
  for (int i = 0; i < n; ++i) c.receiverIds[i] = i + 1;
  c.air = {239, 259, 239, 239};  // SF9, as the firmware sets them
  c.slotMs = 289;
  return c;
}

static void answer(RemoteLogic &r, uint8_t id, RxState state, uint32_t now, uint16_t mv = 3900, int16_t rssi = -90) {
  Packet p;
  p.type = Type::Status;
  p.kit = kKit;
  p.src = id;
  p.dst = proto::ADDR_REMOTE;
  p.seq = r.lastSeq();
  proto::put(p, proto::StatusPayload{state, mv, -90, 20, 0, 5, (uint8_t)(state == RxState::Armed ? 120 : 0)});
  r.onPacket(p, rssi, 5, now);
}

// ---- FIRE button --------------------------------------------------------------

static Event hold(FireControl &f, bool armOn, uint32_t from, uint32_t to) {
  Event got = Event::None;
  for (uint32_t t = from; t < to; t += 10) {
    Event e = f.update(true, armOn, t);
    if (e != Event::None) {
      TEST_ASSERT_EQUAL((int)Event::None, (int)got);  // once per press
      got = e;
    }
  }
  return got;
}

void test_fire_needs_a_full_second_with_arm_on() {
  FireControl f;
  TEST_ASSERT_EQUAL((int)Event::None, (int)hold(f, true, 0, 900));
  TEST_ASSERT_EQUAL((int)Event::None, (int)f.update(false, true, 900));  // a tap does nothing
  TEST_ASSERT_EQUAL((int)Event::Fire, (int)hold(f, true, 2000, 9000));
  TEST_ASSERT_EQUAL((int)Event::None, (int)f.update(false, true, 9000));
}

void test_tap_and_hold_pick_the_target_with_arm_off() {
  FireControl f;
  TEST_ASSERT_EQUAL((int)Event::None, (int)hold(f, false, 0, 300));
  TEST_ASSERT_EQUAL((int)Event::NextTarget, (int)f.update(false, false, 300));
  TEST_ASSERT_EQUAL((int)Event::TargetAll, (int)hold(f, false, 1000, 5000));
  TEST_ASSERT_EQUAL((int)Event::None, (int)f.update(false, false, 5000));
}

void test_press_does_not_count_if_arm_moves_during_it() {
  FireControl f;
  hold(f, false, 0, 500);
  TEST_ASSERT_EQUAL((int)Event::None, (int)hold(f, true, 500, 9000));  // held while arming: never fires
  TEST_ASSERT_EQUAL((int)Event::None, (int)f.update(false, true, 9000));
  hold(f, true, 10000, 10500);
  TEST_ASSERT_EQUAL((int)Event::None, (int)hold(f, false, 10500, 19000));
  TEST_ASSERT_EQUAL((int)Event::None, (int)f.update(false, false, 19000));
  TEST_ASSERT_EQUAL((int)Event::Fire, (int)hold(f, true, 20000, 22000));  // a new press works
}

void test_target_all() {
  RemoteLogic r(config(3), 0);
  r.cycleTarget();
  r.cycleTarget();
  TEST_ASSERT_EQUAL(2, r.target());
  r.targetAll();
  TEST_ASSERT_EQUAL(TARGET_ALL, r.target());
  r.cycleTarget();
  r.armSwitch(false, 0);
  r.armSwitch(true, 0);
  r.targetAll();  // too late: already arming
  TEST_ASSERT_EQUAL(1, r.target());
}

// ---- Lights and screen ----------------------------------------------------------

void test_red_light_only_when_every_target_confirmed() {
  RemoteLogic r(config(2), 0);
  Packet p;
  r.armSwitch(false, 0);
  for (uint32_t t = 0; t < 10000; t += 10) TEST_ASSERT_FALSE(panelLights(r, t).red);
  r.armSwitch(true, 10000);
  TEST_ASSERT_TRUE(r.nextTx(10000, p));
  answer(r, 1, RxState::Armed, 10500);
  r.nextTx(12000, p);
  TEST_ASSERT_FALSE(panelLights(r, 12000).red);
  answer(r, 2, RxState::Armed, 12500);
  r.nextTx(12500, p);
  for (uint32_t t = 12500; t < 13500; t += 10) TEST_ASSERT_TRUE(panelLights(r, t).red);
  r.armSwitch(false, 13500);
  for (uint32_t t = 13500; t < 14500; t += 10) TEST_ASSERT_FALSE(panelLights(r, t).red);
}

void test_screen_words() {
  RemoteLogic r(config(2), 0);
  PanelInfo info;
  info.batteryMv = 3874;
  info.armSwitchOn = true;
  ScreenText s;
  buildScreen(r, info, 0, s);
  TEST_ASSERT_EQUAL_STRING("ARM OFF", s.head);
  TEST_ASSERT_EQUAL_STRING("Switch ARM off, then on", s.hint);  // on at power-up
  TEST_ASSERT_EQUAL_STRING("3.87V", s.battery);
  TEST_ASSERT_EQUAL_STRING("S1 no answer", s.rows[0].main);
  TEST_ASSERT_FALSE(s.live);

  r.armSwitch(false, 0);
  r.armSwitch(true, 0);
  Packet p;
  r.nextTx(0, p);
  answer(r, 1, RxState::Armed, 500, 3999, -101);
  buildScreen(r, info, 600, s);
  TEST_ASSERT_EQUAL_STRING("ARMING", s.head);
  TEST_ASSERT_EQUAL_STRING("1 of 2 confirmed", s.hint);
  TEST_ASSERT_EQUAL_STRING("S1 ARMED", s.rows[0].main);
  TEST_ASSERT_EQUAL_STRING("4.00V -101", s.rows[0].detail);
  TEST_ASSERT_EQUAL_STRING("S2 waiting", s.rows[1].main);
  TEST_ASSERT_TRUE(s.live);

  info.radioError = -2;
  buildScreen(r, info, 600, s);
  TEST_ASSERT_EQUAL_STRING("NO RADIO", s.head);
}

void test_screen_one_target() {
  RemoteLogic r(config(12), 0);
  for (int i = 0; i < 9; ++i) r.cycleTarget();
  ScreenText s;
  buildScreen(r, PanelInfo(), 0, s);
  TEST_ASSERT_EQUAL_STRING("ONLY S9", s.target);
  TEST_ASSERT_EQUAL(1, s.rowCount);
  TEST_ASSERT_EQUAL_STRING("S9 no answer", s.rows[0].main);
}

void test_screen_old_reply_shows_no_answer() {
  RemoteLogic r(config(1), 0);
  Packet p;
  r.ping(0);
  r.nextTx(0, p);
  answer(r, 1, RxState::Holding, 500);
  ScreenText s;
  buildScreen(r, PanelInfo(), 60000, s);
  TEST_ASSERT_EQUAL_STRING("S1 HOLDING", s.rows[0].main);
  buildScreen(r, PanelInfo(), 200000, s);
  TEST_ASSERT_EQUAL_STRING("S1 no answer", s.rows[0].main);
}

void test_screen_long_line_fits() {
  RemoteLogic r(config(80), 0);
  ScreenText s;
  buildScreen(r, PanelInfo(), 0, s);
  TEST_ASSERT_EQUAL(ScreenText::ROWS, s.rowCount);
  TEST_ASSERT_EQUAL_STRING("+74 more", s.rows[6].main);
}

// ---- When to refresh --------------------------------------------------------------

static ScreenText text(const char *head, const char *hint = "", const char *detail = "") {
  ScreenText s = {};
  strcpy(s.head, head);
  strcpy(s.hint, hint);
  strcpy(s.rows[0].detail, detail);
  s.rowCount = 1;
  return s;
}
#define EXPECT(kind, got) TEST_ASSERT_EQUAL((int)Refresh::kind, (int)(got))

void test_schedule_urgent_now_numbers_later() {
  ScreenScheduler s;
  ScreenText a = text("ARM OFF", "x", "3.9V");
  EXPECT(None, s.next(a, Phase::Idle, false, false, 0));  // radio in use
  EXPECT(Full, s.next(a, Phase::Idle, true, false, 0));
  s.started(Refresh::Full, a, 0);
  EXPECT(None, s.next(a, Phase::Idle, true, false, 100000));  // nothing new
  EXPECT(Partial, s.next(text("ARMING", "x", "3.9V"), Phase::Arming, true, false, 10));
  EXPECT(None, s.next(text("ARMING", "x", "3.9V"), Phase::Arming, false, false, 10));
  EXPECT(None, s.next(text("ARMING", "x", "3.9V"), Phase::Arming, true, true, 10));  // FIRE is down
  EXPECT(None, s.next(text("ARM OFF", "y", "3.9V"), Phase::Idle, true, false, 3999));
  EXPECT(Partial, s.next(text("ARM OFF", "y", "3.9V"), Phase::Idle, true, false, 4000));
  EXPECT(None, s.next(text("ARM OFF", "x", "3.8V"), Phase::Idle, true, false, 179999));
  EXPECT(Partial, s.next(text("ARM OFF", "x", "3.8V"), Phase::Idle, true, false, 180000));
}

void test_schedule_full_after_five_but_only_at_rest() {
  ScreenScheduler s;
  ScreenText a = text("ARMED");
  s.started(Refresh::Full, a, 0);
  for (int i = 1; i <= 5; ++i) {
    EXPECT(None, s.next(a, Phase::Idle, true, false, i * 1000 + 20000));
    s.started(Refresh::Partial, a, i * 1000);
  }
  EXPECT(None, s.next(a, Phase::Armed, true, false, 60000));
  EXPECT(None, s.next(a, Phase::Idle, true, false, 14999));
  EXPECT(Full, s.next(a, Phase::Idle, true, false, 15000));
  s.started(Refresh::Full, a, 15000);
  EXPECT(None, s.next(a, Phase::Idle, true, false, 60000));
  EXPECT(Full, s.next(a, Phase::Idle, true, false, 15000 + ScreenScheduler::DAY_MS));
}

void test_schedule_broken_screen_leaves_the_radio_alone() {
  ScreenScheduler s;
  ScreenText a = text("ARMED");
  s.started(Refresh::Partial, a, 1000);
  s.failed(1000);
  EXPECT(None, s.next(a, Phase::Arming, true, false, 100000));
  EXPECT(None, s.next(a, Phase::Armed, true, false, 100000));
  EXPECT(None, s.next(a, Phase::Idle, true, false, 10999));
  EXPECT(Full, s.next(a, Phase::Idle, true, false, 11000));
}

// ---- Flat battery -----------------------------------------------------------------

void test_battery_cutoff() {
  BatteryCutoff b;
  TEST_ASSERT_FALSE(b.update(3200, false, false, Phase::Idle));
  TEST_ASSERT_FALSE(b.update(3200, false, false, Phase::Idle));
  TEST_ASSERT_FALSE(b.update(3300, false, false, Phase::Idle));  // only a dip
  for (int i = 0; i < 2; ++i) TEST_ASSERT_FALSE(b.update(3200, false, false, Phase::Idle));
  TEST_ASSERT_TRUE(b.update(3200, false, false, Phase::Idle));

  BatteryCutoff armed;
  for (int i = 0; i < 9; ++i) TEST_ASSERT_FALSE(armed.update(3000, false, true, Phase::Armed));
  for (int i = 0; i < 9; ++i) TEST_ASSERT_FALSE(armed.update(3000, false, false, Phase::Disarming));
  TEST_ASSERT_TRUE(armed.update(3000, false, false, Phase::Idle));

  BatteryCutoff usb;
  for (int i = 0; i < 9; ++i) TEST_ASSERT_FALSE(usb.update(3000, true, false, Phase::Idle));
}

// ---- The whole transmitter, with a screen, on a simulated line --------------------------

struct Line {
  static constexpr uint32_t AIR = 239, PULSE = 80;
  int loss, refreshMs;
  uint32_t rng = 1, t = 0;
  RemoteLogic remote;
  ScreenScheduler schedule;
  ScreenText shown = {};
  uint32_t screenUntil = 0, onAirUntil = 0;
  int refreshes = 0, clashes = 0, replyClashes = 0;
  bool withScreen = true, fireDown = false;
  struct Unit {
    ReceiverLogic rx;
    Reply pending;
    bool sending;
    uint32_t doneAt, releaseAt;
  };
  std::vector<std::unique_ptr<Unit>> units;

  Line(int n, int lossPercent, int partialMs = 360) : loss(lossPercent), refreshMs(partialMs), remote(config(n), 1000) {
    for (int i = 0; i < n; ++i) {
      ReceiverConfig c;
      c.id = i + 1;
      c.kit = kKit;
      c.slotMs = 289;
      units.emplace_back(new Unit{ReceiverLogic(c, 0), Reply(), false, 0, 0});
    }
    remote.armSwitch(false, 0);
  }
  bool lost() {
    rng = rng * 1103515245u + 12345u;
    return (int)((rng >> 16) % 100) < loss;
  }
  void step() {
    // The transmitter, in the order of its loop()
    if (withScreen && reached(t, screenUntil)) {
      ScreenText want;
      buildScreen(remote, PanelInfo(), t, want);
      Refresh k = schedule.next(want, remote.phase(), remote.radioGap(t), fireDown, t);
      if (k != Refresh::None) {
        schedule.started(k, want, t);
        shown = want;
        screenUntil = t + (k == Refresh::Full ? 2100 : refreshMs);
        refreshes++;
        if (!reached(t, onAirUntil)) clashes++;
      }
    }
    Packet p;
    if ((reached(t, screenUntil) || remote.phase() == Phase::Firing) && remote.nextTx(t, p)) {
      if (!reached(t, screenUntil)) clashes++;
      onAirUntil = t + AIR;
      for (auto &u : units) {
        if (lost()) continue;
        RxInfo in{t + AIR, -95, 6.0f, 3900};
        in.charged = true;
        Reply r = u->rx.onPacket(p, in);
        if (r.valid) u->pending = r;
      }
    }
    for (auto &u : units) {
      if (u->rx.tick(t)) {
        u->releaseAt = t;
        u->pending = u->rx.fired(t + PULSE, 3950, 3600);
      }
      if (u->pending.valid && !u->sending && reached(t, u->pending.sendAtMs)) {
        u->rx.refresh(u->pending, t, true, 0);
        u->sending = true;
        u->doneAt = t + AIR;
      }
      if (u->sending && !reached(t, screenUntil)) replyClashes++;
      if (u->sending && t == u->doneAt) {
        u->sending = u->pending.valid = false;
        if (!lost()) remote.onPacket(u->pending.packet, -96, 5.0f, t);
      }
    }
    ++t;
  }
  void runTo(uint32_t end) {
    while (t < end) step();
  }
  void arm() {
    remote.armSwitch(true, t);
    while (!remote.fireAllowed(t) && t < 600000) step();
  }
  void fire() {
    fireDown = true;
    runTo(t + 1000);
    TEST_ASSERT_TRUE(remote.fireButton(t));
    runTo(t + 200);
    fireDown = false;
  }
};

static void wholeRelease(int n, int loss) {
  Line s(n, loss);
  s.runTo(5000);
  s.arm();
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
  s.runTo(s.t + 60000);  // long enough for the renewals to come round
  while (!s.remote.fireAllowed(s.t) && s.t < 900000) s.step();
  s.fire();
  s.runTo(s.t + 60000);
  for (auto &u : s.units) {
    TEST_ASSERT_TRUE(u->releaseAt);
    TEST_ASSERT_EQUAL_UINT32(s.units[0]->releaseAt, u->releaseAt);
  }
  TEST_ASSERT_EQUAL_STRING("ALL FIRED", s.shown.head);  // not "released": nobody saw the boxes fall
  TEST_ASSERT_EQUAL(0, s.clashes);
  TEST_ASSERT_EQUAL(0, s.replyClashes);
  s.remote.armSwitch(false, s.t);
  s.runTo(s.t + 30000);
  TEST_ASSERT_EQUAL_STRING("ARM OFF", s.shown.head);
}

void test_line_two_receivers() { wholeRelease(2, 0); }
void test_line_19_receivers() { wholeRelease(19, 0); }
void test_line_19_receivers_bad_radio() { wholeRelease(19, 10); }
void test_line_79_receivers() { wholeRelease(79, 0); }

void test_line_screen_says_fired_right_after_the_release() {
  Line s(19, 0);
  s.runTo(5000);
  s.arm();
  s.runTo(s.t + 3000);
  TEST_ASSERT_EQUAL_STRING("ARMED", s.shown.head);
  s.fire();
  while (!s.units[0]->releaseAt) s.step();
  s.runTo(s.t + 400);
  TEST_ASSERT_EQUAL_STRING("FIRED", s.shown.head);
  TEST_ASSERT_EQUAL(0, s.replyClashes);
}

void test_line_screen_changes_as_soon_as_arm_goes_off() {
  Line s(79, 0);
  s.runTo(5000);
  s.arm();
  s.runTo(s.t + 5000);
  s.remote.armSwitch(false, s.t);
  s.runTo(s.t + 400);
  TEST_ASSERT_EQUAL_STRING("DISARMING", s.shown.head);
  s.runTo(s.t + 1500);
  for (auto &u : s.units) TEST_ASSERT_EQUAL((int)RxState::Holding, (int)u->rx.state());
}

void test_line_screen_barely_slows_arming() {
  Line with(79, 10), without(79, 10);
  without.withScreen = false;
  with.runTo(5000);
  without.runTo(5000);
  with.arm();
  without.arm();
  TEST_ASSERT_TRUE(with.t < without.t + without.t / 4);
}

// A slow (cold) or stuck screen must never cost a receiver its FIRE.
void test_line_fire_does_not_wait_for_the_screen() {
  Line s(5, 0, 3000);
  s.runTo(5000);
  s.arm();
  while (reached(s.t, s.screenUntil)) s.step();
  TEST_ASSERT_TRUE(s.remote.fireButton(s.t));
  s.runTo(s.t + 20000);
  for (auto &u : s.units) TEST_ASSERT_TRUE(u->releaseAt);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_fire_needs_a_full_second_with_arm_on);
  RUN_TEST(test_tap_and_hold_pick_the_target_with_arm_off);
  RUN_TEST(test_press_does_not_count_if_arm_moves_during_it);
  RUN_TEST(test_target_all);
  RUN_TEST(test_red_light_only_when_every_target_confirmed);
  RUN_TEST(test_screen_words);
  RUN_TEST(test_screen_one_target);
  RUN_TEST(test_screen_old_reply_shows_no_answer);
  RUN_TEST(test_screen_long_line_fits);
  RUN_TEST(test_schedule_urgent_now_numbers_later);
  RUN_TEST(test_schedule_full_after_five_but_only_at_rest);
  RUN_TEST(test_schedule_broken_screen_leaves_the_radio_alone);
  RUN_TEST(test_battery_cutoff);
  RUN_TEST(test_line_two_receivers);
  RUN_TEST(test_line_19_receivers);
  RUN_TEST(test_line_19_receivers_bad_radio);
  RUN_TEST(test_line_79_receivers);
  RUN_TEST(test_line_screen_says_fired_right_after_the_release);
  RUN_TEST(test_line_screen_changes_as_soon_as_arm_goes_off);
  RUN_TEST(test_line_screen_barely_slows_arming);
  RUN_TEST(test_line_fire_does_not_wait_for_the_screen);
  return UNITY_END();
}
