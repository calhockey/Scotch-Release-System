// Scotch and Porterhouse state machines, plus a simulated radio channel.
#include <unity.h>

#include <memory>
#include <vector>

#include "receiver_logic.h"
#include "remote_logic.h"

using namespace logic;
using proto::Packet;
using proto::RxState;
using proto::Type;

static const uint16_t kKit = 0x5C07;

void setUp() {}
void tearDown() {}

static ReceiverConfig rcfg(uint8_t id) {
  ReceiverConfig c;
  c.id = id;
  c.kit = kKit;
  return c;
}

static Packet cmd(Type t, uint32_t seq, uint8_t dst = proto::ADDR_ALL) {
  Packet p;
  p.type = t;
  p.kit = kKit;
  p.src = proto::ADDR_REMOTE;
  p.dst = dst;
  p.seq = seq;
  return p;
}

static Packet fire(uint32_t seq, uint32_t fireId, uint16_t countdown, uint8_t dst = proto::ADDR_ALL) {
  Packet p = cmd(Type::Fire, seq, dst);
  proto::put(p, proto::FirePayload{fireId, countdown});
  return p;
}

static RxInfo at(uint32_t t) { return RxInfo{t, -90, 7.5f, 4000}; }

// ---- Receiver ---------------------------------------------------------------

void test_boots_holding_and_ignores_fire() {
  ReceiverLogic r(rcfg(1), 0);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  Reply rep = r.onPacket(fire(1, 1, 1000), at(100));
  TEST_ASSERT_FALSE(rep.valid);  // silent
  for (uint32_t t = 100; t < 5000; t += 10) TEST_ASSERT_FALSE(r.tick(t));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
}

void test_arm_then_fire_pulses_once_at_instant() {
  ReceiverLogic r(rcfg(1), 0);
  Reply rep = r.onPacket(cmd(Type::Arm, 1), at(1000));
  TEST_ASSERT_TRUE(rep.valid);
  proto::StatusPayload s;
  TEST_ASSERT_TRUE(proto::get(rep.packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)s.state);
  TEST_ASSERT_EQUAL_UINT32(1000 + 300, rep.sendAtMs);  // slot 1 for a broadcast

  TEST_ASSERT_FALSE(r.onPacket(fire(2, 2, 2500), at(5000)).valid);
  TEST_ASSERT_TRUE(r.releaseScheduled());
  TEST_ASSERT_FALSE(r.tick(7499));
  TEST_ASSERT_TRUE(r.tick(7500));
  TEST_ASSERT_FALSE(r.tick(7501));
  TEST_ASSERT_EQUAL((int)RxState::Released, (int)r.state());

  Reply f = r.fired(7700, 4010, 3700);
  proto::FiredPayload fp;
  TEST_ASSERT_TRUE(proto::get(f.packet, fp));
  TEST_ASSERT_EQUAL_UINT32(2, fp.fireId);
  TEST_ASSERT_EQUAL_UINT16(3700, fp.batteryMinMv);
}

void test_later_copies_do_not_move_the_instant() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 3000), at(1000));    // -> 4000
  r.onPacket(fire(3, 2, 1000), at(2900));    // would be 3900: ignored
  TEST_ASSERT_FALSE(r.tick(3999));
  TEST_ASSERT_TRUE(r.tick(4000));
}

void test_disarms_when_contact_is_lost() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.tick(119999);
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)r.state());
  r.tick(120000);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  r.onPacket(fire(2, 2, 100), at(120100));
  TEST_ASSERT_FALSE(r.tick(130000));
}

void test_accepted_fire_outlives_lost_contact() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 3000), at(119000));
  TEST_ASSERT_FALSE(r.tick(120500));
  TEST_ASSERT_TRUE(r.tick(122000));
}

void test_disarm() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(cmd(Type::Disarm, 2), at(100));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  r.onPacket(fire(3, 3, 100), at(200));
  TEST_ASSERT_FALSE(r.tick(1000));
}

void test_replayed_packets_rejected() {
  ReceiverLogic r(rcfg(1), 50);  // last seq restored from flash
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 40), at(0)).valid);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  TEST_ASSERT_TRUE(r.onPacket(cmd(Type::Arm, 51), at(0)).valid);
  TEST_ASSERT_TRUE(r.takePersistFlag());
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Ping, 51), at(10)).valid);
}

void test_not_for_me_ignored() {
  ReceiverLogic r(rcfg(1), 0);
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 1, 2), at(0)).valid);  // to receiver 2
  Packet fromReceiver = cmd(Type::Arm, 2);
  fromReceiver.src = 7;
  TEST_ASSERT_FALSE(r.onPacket(fromReceiver, at(0)).valid);
  Packet otherKit = cmd(Type::Arm, 3);
  otherKit.kit = kKit + 1;
  TEST_ASSERT_FALSE(r.onPacket(otherKit, at(0)).valid);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
}

void test_duplicate_fire_after_release_answers_without_pulse() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 500), at(100));
  TEST_ASSERT_TRUE(r.tick(600));
  r.fired(700, 4000, 3800);
  Reply again = r.onPacket(fire(3, 2, 500), at(2000));
  TEST_ASSERT_TRUE(again.valid);
  TEST_ASSERT_EQUAL((int)Type::Fired, (int)again.packet.type);
  for (uint32_t t = 2000; t < 5000; t += 10) TEST_ASSERT_FALSE(r.tick(t));
  // A different fire to a released receiver: silent, no pulse
  TEST_ASSERT_FALSE(r.onPacket(fire(4, 99, 100), at(6000)).valid);
  TEST_ASSERT_FALSE(r.tick(7000));
}

void test_reset_only_when_addressed() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 100), at(100));
  r.tick(200);
  r.onPacket(cmd(Type::Reset, 3), at(300));  // broadcast: refused
  TEST_ASSERT_EQUAL((int)RxState::Released, (int)r.state());
  r.onPacket(cmd(Type::Reset, 4, 1), at(400));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
}

void test_excessive_countdown_refused() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 60000), at(100));
  TEST_ASSERT_FALSE(r.releaseScheduled());
}

void test_millis_wrap() {
  ReceiverLogic r(rcfg(1), 0);
  uint32_t t0 = 0xFFFFF000u;
  r.onPacket(cmd(Type::Arm, 1), at(t0));
  r.onPacket(fire(2, 2, 3000), at(t0 + 1000));  // instant wraps past zero
  TEST_ASSERT_FALSE(r.tick(t0 + 3999));
  TEST_ASSERT_TRUE(r.tick(t0 + 4000));
}

// ---- Remote -------------------------------------------------------------------

static RemoteConfig mcfg() {
  RemoteConfig c;
  c.kit = kKit;
  return c;
}

void test_arm_switch_on_at_boot_ignored() {
  RemoteLogic m(mcfg(), 0);
  m.armSwitch(true, 0);
  TEST_ASSERT_EQUAL((int)Phase::Idle, (int)m.phase());
  m.armSwitch(false, 10);
  m.armSwitch(true, 20);
  TEST_ASSERT_EQUAL((int)Phase::Arming, (int)m.phase());
}

void test_fire_blocked_until_all_armed() {
  RemoteLogic m(mcfg(), 0);
  TEST_ASSERT_FALSE(m.fireButton(0));
  m.armSwitch(false, 0);
  m.armSwitch(true, 0);
  TEST_ASSERT_FALSE(m.fireButton(10));
}

void test_target_cycle() {
  RemoteLogic m(mcfg(), 0);
  TEST_ASSERT_EQUAL(TARGET_ALL, m.target());
  m.cycleTarget();
  TEST_ASSERT_EQUAL(1, m.target());
  m.cycleTarget();
  TEST_ASSERT_EQUAL(2, m.target());
  m.cycleTarget();
  TEST_ASSERT_EQUAL(TARGET_ALL, m.target());
}

// ---- Whole system over a simulated channel ------------------------------------

struct Sim {
  RemoteLogic remote;
  ReceiverLogic rx[2];
  // dropDown[i](n): drop the n-th remote packet to receiver i
  bool (*drop)(int receiver, int n, Type t) = nullptr;
  int sent = 0;
  uint32_t releaseAt[2] = {0, 0};
  bool released[2] = {false, false};
  Reply pending[2];
  uint32_t airtime = 260;

  Sim() : remote(mcfg(), 1000), rx{ReceiverLogic(rcfg(1), 0), ReceiverLogic(rcfg(2), 0)} {}

  void run(uint32_t from, uint32_t to) {
    for (uint32_t t = from; t < to; ++t) {
      Packet p;
      if (remote.nextTx(t, p)) {
        int n = sent++;
        for (int i = 0; i < 2; ++i) {
          if (drop && drop(i, n, p.type)) continue;
          Reply r = rx[i].onPacket(p, RxInfo{t + airtime, -95, 6.0f, 3900});
          if (r.valid) pending[i] = r;
        }
      }
      for (int i = 0; i < 2; ++i) {
        if (rx[i].tick(t)) {
          releaseAt[i] = t;
          released[i] = true;
          pending[i] = rx[i].fired(t + 200, 3950, 3600);
        }
        if (pending[i].valid && reached(t, pending[i].sendAtMs + airtime)) {
          remote.onPacket(pending[i].packet, -96, 5.0f, t);
          pending[i].valid = false;
        }
      }
    }
  }
};

void test_system_happy_path_simultaneous_release() {
  Sim s;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  TEST_ASSERT_EQUAL((int)Phase::Armed, (int)s.remote.phase());
  TEST_ASSERT_EQUAL((int)Result::Armed, (int)s.remote.row(1)->result);
  TEST_ASSERT_EQUAL((int)Result::Armed, (int)s.remote.row(2)->result);
  TEST_ASSERT_TRUE(s.remote.fireButton(3000));
  s.run(3000, 12000);
  TEST_ASSERT_TRUE(s.released[0] && s.released[1]);
  TEST_ASSERT_EQUAL_UINT32(s.releaseAt[0], s.releaseAt[1]);
  TEST_ASSERT_UINT32_WITHIN(1, s.remote.releaseAtMs(), s.releaseAt[0]);
  TEST_ASSERT_EQUAL((int)Phase::Done, (int)s.remote.phase());
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)s.remote.row(1)->result);
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)s.remote.row(2)->result);
}

static bool dropFirstFiresToR2(int receiver, int, Type t) {
  static int fires = 0;
  if (receiver == 1 && t == Type::Fire) return fires++ < 4;  // misses 4 copies
  return false;
}

void test_system_missed_copies_still_simultaneous() {
  Sim s;
  s.drop = dropFirstFiresToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  TEST_ASSERT_TRUE(s.remote.fireButton(3000));
  s.run(3000, 12000);
  TEST_ASSERT_TRUE(s.released[0] && s.released[1]);
  TEST_ASSERT_EQUAL_UINT32(s.releaseAt[0], s.releaseAt[1]);
}

static bool dropAllFiresToR2(int receiver, int, Type t) { return receiver == 1 && t == Type::Fire; }

void test_system_receiver_that_hears_nothing_shows_failed() {
  Sim s;
  s.drop = dropAllFiresToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  TEST_ASSERT_TRUE(s.remote.fireButton(3000));
  s.run(3000, 20000);
  TEST_ASSERT_TRUE(s.released[0]);
  TEST_ASSERT_FALSE(s.released[1]);
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)s.remote.row(1)->result);
  TEST_ASSERT_EQUAL((int)Result::Failed, (int)s.remote.row(2)->result);
}

static bool dropArmsToR2(int receiver, int, Type t) { return receiver == 1 && t == Type::Arm; }

void test_system_unarmed_receiver_blocks_fire() {
  Sim s;
  s.drop = dropArmsToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 10000);
  TEST_ASSERT_EQUAL((int)Result::Failed, (int)s.remote.row(2)->result);
  TEST_ASSERT_FALSE(s.remote.fireButton(10000));
  TEST_ASSERT_FALSE(s.released[0] || s.released[1]);
}

static bool dropFirstArmToR2(int receiver, int n, Type t) { return receiver == 1 && t == Type::Arm && n == 0; }

void test_system_arm_retry() {
  Sim s;
  s.drop = dropFirstArmToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 5000);
  TEST_ASSERT_EQUAL((int)Result::Armed, (int)s.remote.row(2)->result);
  TEST_ASSERT_TRUE(s.remote.fireButton(5000));
}

void test_system_stays_armed_until_switched_off() {
  Sim s;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 600000);  // ten minutes
  TEST_ASSERT_TRUE(s.remote.fireAllowed(600000));
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)s.rx[0].state());
  TEST_ASSERT_TRUE(s.remote.fireButton(600000));
  s.run(600000, 610000);
  TEST_ASSERT_TRUE(s.released[0] && s.released[1]);
}

void test_system_switched_off_after_a_missed_fire_disarms_the_rest() {
  Sim s;
  s.drop = dropAllFiresToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  TEST_ASSERT_TRUE(s.remote.fireButton(3000));
  s.run(3000, 20000);
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)s.rx[1].state());
  s.remote.armSwitch(false, 20000);
  s.run(20000, 23000);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.rx[1].state());
  TEST_ASSERT_EQUAL((int)RxState::Released, (int)s.rx[0].state());
  TEST_ASSERT_EQUAL((int)Phase::Idle, (int)s.remote.phase());
}

static bool dropFirstDisarmsToR2(int receiver, int, Type t) {
  static int n = 0;
  return receiver == 1 && t == Type::Disarm && n++ < 3;
}

void test_system_disarm_repeats_until_confirmed() {
  Sim s;
  s.drop = dropFirstDisarmsToR2;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  s.remote.armSwitch(false, 3000);
  s.run(3000, 9000);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.rx[1].state());
  TEST_ASSERT_EQUAL((int)Phase::Idle, (int)s.remote.phase());
  TEST_ASSERT_EQUAL((int)Result::None, (int)s.remote.row(2)->result);
}

void test_system_disarm_switch() {
  Sim s;
  s.remote.armSwitch(false, 0);
  s.remote.armSwitch(true, 0);
  s.run(0, 3000);
  s.remote.armSwitch(false, 3000);
  s.run(3000, 6000);
  TEST_ASSERT_EQUAL((int)Phase::Idle, (int)s.remote.phase());
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.rx[0].state());
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.rx[1].state());
}

// ---- A long line: many receivers, one shared channel ----------------------------

struct LineSim {
  static constexpr uint32_t AIR = 239, SLOT = 289;  // SF9, as the firmware sets them
  uint32_t chargeMs;
  int lossPercent;
  uint32_t rng = 1;
  RemoteLogic remote;
  struct Unit {
    ReceiverLogic rx;
    Reply pending;
    bool sending = false;
    uint32_t doneAt = 0;
    bool wasArmed = false;
    uint32_t armedAt = 0, releaseAt = 0;
    bool released = false;
  };
  std::vector<std::unique_ptr<Unit>> units;
  int armsSent = 0, overlaps = 0;
  uint32_t dead = 0;  // ID that never answers

  static RemoteConfig cfg(int n) {
    RemoteConfig c = mcfg();
    c.receiverCount = n;
    for (int i = 0; i < n; ++i) c.receiverIds[i] = i + 1;
    c.air = {AIR, 259, AIR, AIR};
    c.slotMs = SLOT;
    return c;
  }
  LineSim(int n, uint32_t charge, int loss) : chargeMs(charge), lossPercent(loss), remote(cfg(n), 1000) {
    for (int i = 0; i < n; ++i) {
      ReceiverConfig c = rcfg(i + 1);
      c.slotMs = SLOT;
      units.emplace_back(new Unit{ReceiverLogic(c, 0), Reply(), false, 0, false, 0, 0, false});
    }
    remote.armSwitch(false, 0);
    remote.armSwitch(true, 0);
  }
  bool lost() {
    rng = rng * 1103515245u + 12345u;
    return (int)((rng >> 16) % 100) < lossPercent;
  }
  bool charged(const Unit &u, uint32_t t) {
    return u.rx.state() == RxState::Armed && u.wasArmed && t - u.armedAt >= chargeMs;
  }
  bool step(uint32_t t) {
    Packet p;
    if (remote.nextTx(t, p)) {
      armsSent += p.type == Type::Arm;
      for (auto &u : units) {
        if (u->sending) overlaps++;
        if (lost() || (dead && p.dst == dead) || (dead && u == units[dead - 1])) continue;
        RxInfo in{t + AIR, -95, 6.0f, 3900};
        in.charged = charged(*u, t);
        Reply r = u->rx.onPacket(p, in);
        if (r.valid) u->pending = r;
      }
    }
    int onAir = 0;
    for (auto &u : units) {
      bool armed = u->rx.state() == RxState::Armed;
      if (armed && !u->wasArmed) u->armedAt = t;
      u->wasArmed = armed;
      if (u->rx.tick(t)) {
        u->releaseAt = t;
        u->released = true;
        u->pending = u->rx.fired(t + 80, 3950, 3600);
      }
      if (u->pending.valid && !u->sending && reached(t, u->pending.sendAtMs)) {
        u->rx.refresh(u->pending, t, charged(*u, t), 0);
        u->sending = true;
        u->doneAt = t + AIR;
      }
      if (u->sending && t == u->doneAt) {
        u->sending = u->pending.valid = false;
        if (!lost()) remote.onPacket(u->pending.packet, -96, 5.0f, t);
      }
      onAir += u->sending;
    }
    if (onAir > 1) overlaps++;
    return true;
  }
  uint32_t t = 0;
  void runTo(uint32_t end) {
    for (; t < end; ++t) step(t);
  }
  void runWhile(Phase ph, uint32_t limit) {
    while (remote.phase() == ph && t < limit) step(t++);
  }
};

void test_status_refreshed_just_before_sending() {
  ReceiverLogic r(rcfg(3), 0);
  RxInfo in = at(1000);
  in.charged = false;
  in.flags = proto::STATUS_FLAG_CAP_LIVE;
  in.batteryMv = 3400;
  Reply rep = r.onPacket(cmd(Type::Arm, 1), in);
  proto::StatusPayload s;
  TEST_ASSERT_TRUE(proto::get(rep.packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.state);  // not charged yet

  Reply later = rep;
  r.refresh(later, 1900, false, 0);
  TEST_ASSERT_TRUE(proto::get(later.packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.state);  // still not charged

  r.refresh(later, 1900, true, proto::STATUS_FLAG_CAP_LIVE);
  TEST_ASSERT_TRUE(proto::get(later.packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)s.state);
  TEST_ASSERT_EQUAL(proto::STATUS_FLAG_CAP_LIVE | proto::STATUS_FLAG_LOW_BATTERY, s.flags);
  TEST_ASSERT_EQUAL(120, s.armSecondsLeft);

  // The supply failed while the reply waited: it must not say armed.
  r.supplyFault();
  r.refresh(later, 1950, false, proto::STATUS_FLAG_SUPPLY_FAULT);
  TEST_ASSERT_TRUE(proto::get(later.packet, s));
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)s.state);
  TEST_ASSERT_TRUE(s.flags & proto::STATUS_FLAG_SUPPLY_FAULT);
  TEST_ASSERT_EQUAL(0, s.armSecondsLeft);
}

void test_refresh_leaves_fired_alone() {
  ReceiverLogic r(rcfg(1), 0);
  r.onPacket(cmd(Type::Arm, 1), at(0));
  r.onPacket(fire(2, 2, 500), at(100));
  r.tick(600);
  Reply f = r.fired(700, 4000, 3800);
  r.refresh(f, 900, false, 0xFF);
  proto::FiredPayload fp;
  TEST_ASSERT_TRUE(proto::get(f.packet, fp));
  TEST_ASSERT_EQUAL_UINT32(2, fp.fireId);
  TEST_ASSERT_EQUAL_UINT16(3800, fp.batteryMinMv);
}

void test_id_list_check() {
  static constexpr uint8_t ok[] = {1, 2, MAX_RECEIVERS}, twice[] = {1, 2, 1}, zero[] = {0}, high[] = {MAX_RECEIVERS + 1};
  static constexpr uint8_t tooMany[MAX_RECEIVERS + 1] = {};
  static_assert(validIds(ok, 3), "");
  static_assert(!validIds(twice, 3), "");
  static_assert(!validIds(zero, 1), "");
  static_assert(!validIds(high, 1), "");
  static_assert(!validIds(tooMany, sizeof tooMany), "");
  static_assert(!validIds(ok, 0), "");
  TEST_ASSERT_TRUE(validIds(ok, 3));
}

void test_system_full_km_line_charging_receivers() {
  LineSim s(19, 500, 0);
  s.runWhile(Phase::Arming, 60000);
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
  TEST_ASSERT_TRUE(s.t < 8000);
  TEST_ASSERT_TRUE(s.armsSent <= 3);  // only receiver 1 or 2 can still be charging in its slot
  TEST_ASSERT_EQUAL(0, s.overlaps);
  uint32_t pressed = s.t;
  TEST_ASSERT_TRUE(s.remote.fireButton(pressed));
  s.runTo(pressed + 20000);
  for (auto &u : s.units) {
    TEST_ASSERT_TRUE(u->released);
    TEST_ASSERT_EQUAL_UINT32(s.units[0]->releaseAt, u->releaseAt);
  }
  TEST_ASSERT_EQUAL((int)Phase::Done, (int)s.remote.phase());
  TEST_ASSERT_EQUAL(19, s.remote.countResult(Result::Fired));
}

void test_system_four_km_line() {
  LineSim s(79, 500, 0);
  s.runWhile(Phase::Arming, 60000);
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
  TEST_ASSERT_TRUE(s.t < 25000);
  s.runTo(300000);  // take as long as you like
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
  TEST_ASSERT_EQUAL(0, s.overlaps);
  uint32_t pressed = s.t;
  TEST_ASSERT_TRUE(s.remote.fireButton(pressed));
  s.runTo(pressed + 40000);
  TEST_ASSERT_EQUAL(79, s.remote.countResult(Result::Fired));
  for (auto &u : s.units) TEST_ASSERT_EQUAL_UINT32(s.units[0]->releaseAt, u->releaseAt);
}

static void bad_radio(int receivers, int lossPercent) {
  // Packets lost each way. Whenever FIRE is allowed, every receiver
  // really is armed, charged and stays armed past the release.
  for (uint32_t seed = 1; seed <= 5; ++seed) {
    LineSim s(receivers, 500, lossPercent);
    s.rng = seed * 7919;
    s.runWhile(Phase::Arming, 180000);
    TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
    uint32_t allowed = 0, end = s.t + 200000;
    for (; s.t < end; ++s.t) {
      s.step(s.t);
      if (!s.remote.fireAllowed(s.t)) continue;
      allowed++;
      if (s.t % 50) continue;
      for (auto &u : s.units) {
        ReceiverLogic later = u->rx;
        TEST_ASSERT_TRUE(s.charged(*u, s.t));
        later.tick(s.t + 3000);
        TEST_ASSERT_EQUAL((int)RxState::Armed, (int)later.state());
      }
    }
    TEST_ASSERT_TRUE(allowed > 180000);
  }
}

void test_system_bad_radio_only_makes_arming_slower() {
  bad_radio(19, 20);
  bad_radio(79, 10);
}

void test_system_one_dead_receiver_blocks_fire_until_it_answers() {
  LineSim s(79, 500, 0);
  s.dead = 12;
  for (; s.t < 300000; ++s.t) {
    s.step(s.t);
    TEST_ASSERT_FALSE(s.remote.fireAllowed(s.t));
  }
  TEST_ASSERT_EQUAL(78, s.remote.countResult(Result::Armed));  // the others don't lapse
  int first[4];
  TEST_ASSERT_EQUAL(4, s.remote.attentionOrder(first, 4));
  TEST_ASSERT_EQUAL(12, s.remote.rows()[first[0]].id);
  TEST_ASSERT_EQUAL((int)Result::Failed, (int)s.remote.row(12)->result);
  s.dead = 0;
  s.runTo(310000);
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
}

void test_system_armed_light_goes_out_when_a_receiver_drops_off() {
  LineSim s(19, 500, 0);
  s.runTo(30000);
  TEST_ASSERT_TRUE(s.remote.fireAllowed(s.t));
  s.dead = 7;
  s.runTo(50000);
  TEST_ASSERT_FALSE(s.remote.fireAllowed(s.t));
}

void test_system_receivers_disarm_when_the_transmitter_dies() {
  LineSim s(19, 500, 0);
  s.runTo(30000);
  for (auto &u : s.units) {
    TEST_ASSERT_EQUAL((int)RxState::Armed, (int)u->rx.state());
    TEST_ASSERT_FALSE(u->rx.tick(30000 + 121000));
    TEST_ASSERT_EQUAL((int)RxState::Holding, (int)u->rx.state());
  }
}

void test_system_disarm_copies_reach_a_long_line_quickly() {
  LineSim s(MAX_RECEIVERS, 500, 0);
  s.runWhile(Phase::Arming, 60000);
  uint32_t off = s.t;
  s.remote.armSwitch(false, off);
  int copies = 0;
  for (; s.t < off + 700; ++s.t) {
    uint32_t before = s.remote.lastSeq();
    s.step(s.t);
    copies += s.remote.lastSeq() - before;
  }
  TEST_ASSERT_EQUAL(2, copies);
  for (auto &u : s.units) TEST_ASSERT_EQUAL((int)RxState::Holding, (int)u->rx.state());
  s.runWhile(Phase::Disarming, 60000);
  TEST_ASSERT_EQUAL((int)Phase::Idle, (int)s.remote.phase());
  TEST_ASSERT_EQUAL(0, s.overlaps);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_boots_holding_and_ignores_fire);
  RUN_TEST(test_arm_then_fire_pulses_once_at_instant);
  RUN_TEST(test_later_copies_do_not_move_the_instant);
  RUN_TEST(test_disarms_when_contact_is_lost);
  RUN_TEST(test_accepted_fire_outlives_lost_contact);
  RUN_TEST(test_disarm);
  RUN_TEST(test_replayed_packets_rejected);
  RUN_TEST(test_not_for_me_ignored);
  RUN_TEST(test_duplicate_fire_after_release_answers_without_pulse);
  RUN_TEST(test_reset_only_when_addressed);
  RUN_TEST(test_excessive_countdown_refused);
  RUN_TEST(test_millis_wrap);
  RUN_TEST(test_arm_switch_on_at_boot_ignored);
  RUN_TEST(test_fire_blocked_until_all_armed);
  RUN_TEST(test_target_cycle);
  RUN_TEST(test_system_happy_path_simultaneous_release);
  RUN_TEST(test_system_missed_copies_still_simultaneous);
  RUN_TEST(test_system_receiver_that_hears_nothing_shows_failed);
  RUN_TEST(test_system_unarmed_receiver_blocks_fire);
  RUN_TEST(test_system_arm_retry);
  RUN_TEST(test_system_stays_armed_until_switched_off);
  RUN_TEST(test_system_switched_off_after_a_missed_fire_disarms_the_rest);
  RUN_TEST(test_system_disarm_repeats_until_confirmed);
  RUN_TEST(test_system_disarm_switch);
  RUN_TEST(test_status_refreshed_just_before_sending);
  RUN_TEST(test_refresh_leaves_fired_alone);
  RUN_TEST(test_id_list_check);
  RUN_TEST(test_system_full_km_line_charging_receivers);
  RUN_TEST(test_system_four_km_line);
  RUN_TEST(test_system_bad_radio_only_makes_arming_slower);
  RUN_TEST(test_system_one_dead_receiver_blocks_fire_until_it_answers);
  RUN_TEST(test_system_armed_light_goes_out_when_a_receiver_drops_off);
  RUN_TEST(test_system_receivers_disarm_when_the_transmitter_dies);
  RUN_TEST(test_system_disarm_copies_reach_a_long_line_quickly);
  return UNITY_END();
}
