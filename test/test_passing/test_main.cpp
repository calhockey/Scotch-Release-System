// Receivers passing messages along for ones that can't hear the transmitter.
//
// The simulation here is stricter than the one in test_logic: real signed bytes,
// who can hear whom, collisions, units that hear nothing and do nothing else while
// they send, and a different clock in every unit.
#include <stdio.h>
#include <unity.h>

#include <functional>
#include <memory>
#include <vector>

#include "receiver_logic.h"
#include "remote_logic.h"

using namespace logic;
using proto::Packet;
using proto::RxState;
using proto::Type;

static const uint16_t kKit = 0x5C07;
static const proto::Key kKey = {{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16}};
static const proto::Airtimes kAir = proto::airtimes(9, 125000, 5, 16);  // as the firmware sets them

void setUp() {}
void tearDown() {}

// ---- One receiver: the rules --------------------------------------------------

static ReceiverConfig rcfg(uint8_t id) {
  ReceiverConfig c;
  c.id = id;
  c.kit = kKit;
  c.air = kAir;
  c.slotMs = kAir.longest + 50;
  return c;
}

static Packet cmd(Type t, uint32_t seq, uint8_t dst, uint8_t via, bool passedOn = false) {
  Packet p;
  p.type = t;
  p.kit = kKit;
  p.dst = dst;
  p.via = via;
  p.passedOn = passedOn;
  p.seq = seq;
  return p;
}

static Packet fire(uint32_t seq, uint16_t countdown, uint8_t dst, uint8_t via, bool passedOn = false) {
  Packet p = cmd(Type::Fire, seq, dst, via, passedOn);
  proto::put(p, proto::FirePayload{77, countdown});
  return p;
}

static RxInfo at(uint32_t t) { return RxInfo{t, -90, 7.5f, 4000}; }

void test_packet_names_who_passes_it_along() {
  Packet p = fire(9, 2000, 7, 6), q;
  uint8_t direct[proto::MAX_PACKET], buf[proto::MAX_PACKET];
  size_t n = proto::encode(p, kKey, buf, sizeof buf);
  p.via = 0;
  TEST_ASSERT_EQUAL(n - 1, proto::encode(p, kKey, direct, sizeof direct));  // direct packets are no longer than before
  TEST_ASSERT_EQUAL((int)proto::DecodeError::Ok, (int)proto::decode(buf, n, kKit, kKey, q));
  TEST_ASSERT_EQUAL(6, q.via);
  TEST_ASSERT_FALSE(q.passedOn);
  TEST_ASSERT_EQUAL(6, q.payloadLen);
  TEST_ASSERT_EQUAL((int)Type::Fire, (int)q.type);
  for (size_t i = 0; i < n * 8; ++i) {  // both new fields are signed
    buf[i / 8] ^= 1 << (i % 8);
    TEST_ASSERT_TRUE(proto::decode(buf, n, kKit, kKey, q) != proto::DecodeError::Ok);
    buf[i / 8] ^= 1 << (i % 8);
  }
  p.passedOn = true;  // a copy nobody passed on
  TEST_ASSERT_EQUAL(0, proto::encode(p, kKey, buf, sizeof buf));
}

void test_passing_arm_along_does_not_arm_the_helper() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 1, 7, 6), at(1000)).valid);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  TEST_ASSERT_FALSE(r.nextPassOn(1019, out));
  TEST_ASSERT_TRUE(r.nextPassOn(1020, out));
  TEST_ASSERT_TRUE(out.passedOn);
  TEST_ASSERT_EQUAL(1, out.seq);  // still the transmitter's number
  TEST_ASSERT_EQUAL(7, out.dst);
  TEST_ASSERT_EQUAL(proto::ADDR_REMOTE, out.src);
  TEST_ASSERT_FALSE(r.nextPassOn(1021, out));  // once
}

void test_passing_does_not_keep_the_helper_armed() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  r.onPacket(cmd(Type::Arm, 1, 6, 0), at(0));
  r.onPacket(cmd(Type::Arm, 2, 7, 6), at(100000));
  TEST_ASSERT_TRUE(r.nextPassOn(100020, out));
  r.tick(120000);
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
}

void test_only_passes_what_it_was_asked_to() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  uint32_t t = 1000, seq = 1;
  auto passes = [&](Packet p) {
    p.seq = seq++;
    r.onPacket(p, at(t));
    bool yes = r.nextPassOn(t + 20, out);
    t += 1000;
    return yes;
  };
  TEST_ASSERT_TRUE(passes(cmd(Type::Ping, 0, 7, 6)));
  TEST_ASSERT_TRUE(passes(cmd(Type::Disarm, 0, proto::ADDR_ALL, 6)));
  TEST_ASSERT_FALSE(passes(cmd(Type::Arm, 0, 7, 0)));                     // not asked
  TEST_ASSERT_FALSE(passes(cmd(Type::Arm, 0, 7, 5)));                     // someone else asked
  TEST_ASSERT_FALSE(passes(cmd(Type::Arm, 0, 7, 5, true)));               // someone else's copy
  TEST_ASSERT_FALSE(passes(cmd(Type::Arm, 0, 7, 6, true)));               // its own copy
  TEST_ASSERT_FALSE(passes(cmd(Type::Reset, 0, 7, 6)));                   // RESET is for the receiver in your hand
  TEST_ASSERT_FALSE(passes(cmd(Type::Arm, 0, proto::ADDR_ALL, 6)));       // ARM is passed to one at a time
  // A recording of a request it has already dealt with
  Packet old = cmd(Type::Arm, 1, 7, 6);
  r.onPacket(old, at(t));
  TEST_ASSERT_FALSE(r.nextPassOn(t + 20, out));
}

void test_newer_message_cancels_a_waiting_copy() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  r.onPacket(cmd(Type::Arm, 1, 7, 6), at(1000));
  r.onPacket(cmd(Type::Disarm, 2, proto::ADDR_ALL, 0), at(1010));  // ARM went off meanwhile
  TEST_ASSERT_FALSE(r.nextPassOn(1100, out));
  // ... even one meant for somebody else
  r.onPacket(cmd(Type::Arm, 3, 7, 6), at(2000));
  r.onPacket(cmd(Type::Disarm, 4, 9, 0), at(2010));
  TEST_ASSERT_FALSE(r.nextPassOn(2100, out));
  // and a copy that got stuck is not sent late
  r.onPacket(cmd(Type::Arm, 5, 7, 6), at(3000));
  TEST_ASSERT_FALSE(r.nextPassOn(3600, out));
  TEST_ASSERT_FALSE(r.nextPassOn(3601, out));
}

void test_passed_on_copy_is_checked_like_a_direct_message() {
  ReceiverLogic r(rcfg(7), 50);
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 50, 7, 6, true), at(0)).valid);  // old
  TEST_ASSERT_FALSE(r.onPacket(fire(51, 1000, 7, 6, true), at(10)).valid);     // not armed
  TEST_ASSERT_FALSE(r.releaseScheduled());
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 52, 8, 6, true), at(20)).valid);  // not for me
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  TEST_ASSERT_TRUE(r.onPacket(cmd(Type::Arm, 53, 7, 6, true), at(30)).valid);
  TEST_ASSERT_EQUAL((int)RxState::Armed, (int)r.state());
  TEST_ASSERT_TRUE(r.takePersistFlag());
  r.onPacket(cmd(Type::Disarm, 54, proto::ADDR_ALL, 0), at(40));
  TEST_ASSERT_FALSE(r.onPacket(cmd(Type::Arm, 53, 7, 6, true), at(50)).valid);  // an ARM from before ARM off
  TEST_ASSERT_EQUAL((int)RxState::Holding, (int)r.state());
  r.onPacket(cmd(Type::Arm, 55, 7, 6, true), at(60));
  r.onPacket(fire(56, 60000, 7, 6, true), at(70));  // countdown too long
  TEST_ASSERT_FALSE(r.releaseScheduled());
}

void test_hearing_both_copies_acts_once_and_answers_at_the_same_time() {
  uint32_t passedEnd = 1000 + 20 + kAir.longestVia;
  ReceiverLogic both(rcfg(7), 0), copyOnly(rcfg(7), 0);
  Reply a = both.onPacket(cmd(Type::Arm, 1, 7, 6), at(1000));
  TEST_ASSERT_TRUE(a.valid);
  TEST_ASSERT_FALSE(both.onPacket(cmd(Type::Arm, 1, 7, 6, true), at(passedEnd)).valid);
  Reply b = copyOnly.onPacket(cmd(Type::Arm, 1, 7, 6, true), at(passedEnd));
  TEST_ASSERT_EQUAL_UINT32(a.sendAtMs, b.sendAtMs);  // after the helper has finished sending
  TEST_ASSERT_EQUAL(6, a.packet.via);
  TEST_ASSERT_EQUAL(6, b.packet.via);
}

void test_answer_goes_back_once_and_only_if_expected() {
  ReceiverLogic r(rcfg(6), 0), far(rcfg(7), 0);
  Packet out;
  r.onPacket(cmd(Type::Arm, 1, 7, 6), at(1000));
  TEST_ASSERT_TRUE(r.nextPassOn(1020, out));
  Reply a = far.onPacket(out, at(1280));
  Packet wrong = a.packet;
  wrong.seq = 9;
  r.onPacket(wrong, at(1600));
  TEST_ASSERT_FALSE(r.nextPassOn(1620, out));
  wrong = a.packet;
  wrong.src = 8;
  r.onPacket(wrong, at(1600));
  TEST_ASSERT_FALSE(r.nextPassOn(1620, out));
  r.onPacket(a.packet, at(1600));
  TEST_ASSERT_TRUE(r.nextPassOn(1620, out));
  TEST_ASSERT_TRUE(out.passedOn);
  TEST_ASSERT_EQUAL(7, out.src);
  r.onPacket(a.packet, at(1900));
  TEST_ASSERT_FALSE(r.nextPassOn(1920, out));
}

void test_passed_on_countdown_points_at_the_same_instant() {
  for (uint32_t delay : {20u, 21u, 90u, 300u}) {
    ReceiverLogic r(rcfg(6), 0);
    Packet out;
    r.onPacket(cmd(Type::Arm, 1, 6, 0), at(0));
    r.onPacket(fire(2, 2500, proto::ADDR_ALL, 6), at(1000));  // release at 3500
    TEST_ASSERT_TRUE(r.releaseScheduled());
    TEST_ASSERT_TRUE(r.nextPassOn(1000 + delay, out));
    proto::FirePayload f;
    TEST_ASSERT_TRUE(proto::get(out, f));
    TEST_ASSERT_EQUAL_UINT32(3500, 1000 + delay + kAir.fireVia + f.countdownMs);
    TEST_ASSERT_EQUAL_UINT32(77, f.fireId);
  }
}

void test_fire_copy_never_overlaps_a_release() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  r.onPacket(cmd(Type::Arm, 1, 6, 0), at(0));
  r.onPacket(fire(2, 2500, proto::ADDR_ALL, 0), at(1000));  // my release is at 3500
  uint16_t left = 20 + kAir.fireVia + 29;                   // too little time to pass this one on
  r.onPacket(fire(3, left, proto::ADDR_ALL, 6), at(3500 - left));
  TEST_ASSERT_FALSE(r.nextPassOn(3500 - left + 20, out));
  // Nor anything else that would make its own release late
  r.onPacket(cmd(Type::Ping, 4, 7, 6), at(3200));
  TEST_ASSERT_FALSE(r.nextPassOn(3300, out));
  TEST_ASSERT_TRUE(r.tick(3500));
}

void test_fire_for_one_receiver_does_not_release_the_helper() {
  ReceiverLogic r(rcfg(6), 0);
  Packet out;
  r.onPacket(cmd(Type::Arm, 1, 6, 0), at(0));  // even if armed
  r.onPacket(fire(2, 2000, 7, 6), at(1000));
  TEST_ASSERT_TRUE(r.nextPassOn(1020, out));
  TEST_ASSERT_FALSE(r.releaseScheduled());
}

// ---- A line where not everyone hears the transmitter --------------------------

struct Mesh {
  using Hears = std::function<bool(int from, int to)>;  // 0 is the transmitter
  struct Node {
    std::unique_ptr<ReceiverLogic> rx;
    Reply queued;
    uint32_t clock = 0;    // this unit's millis() minus sim time
    uint32_t busyUntil = 0;  // sending or pulsing: loop() is stuck
    bool dead = false;
    bool wasArmed = false;
    uint32_t armedAt = 0;
    bool released = false;
    uint32_t releasedAt = 0;
    int sent = 0;
  };
  struct OnAir {
    int from;
    uint32_t start, end;
    std::vector<uint8_t> bytes;
    std::vector<bool> spoilt;
  };
  static constexpr uint32_t CHARGE_MS = 500;

  Hears hears;
  int lossPercent;
  uint32_t rng;
  std::unique_ptr<RemoteLogic> remote;
  std::vector<Node> node;  // node[0] is the transmitter
  std::vector<OnAir> air;
  std::vector<std::vector<uint8_t>> recorded;
  bool record = false;
  uint32_t t = 0;
  int collisions = 0, releases = 0, helperSends = 0;

  Mesh(int n, Hears h, int loss = 0, uint32_t seed = 1) : hears(h), lossPercent(loss), rng(seed * 7919), node(n + 1) {
    RemoteConfig c;
    c.kit = kKit;
    c.receiverCount = n;
    for (int i = 0; i < n; ++i) c.receiverIds[i] = i + 1;
    c.air = kAir;
    c.slotMs = kAir.longest + 50;
    remote.reset(new RemoteLogic(c, 1000));
    for (int i = 0; i <= n; ++i) node[i].clock = i * 0x3FFF1234u;  // some wrap during the test
    for (int i = 1; i <= n; ++i) node[i].rx.reset(new ReceiverLogic(rcfg(i), 0));
    remote->armSwitch(false, now(0));
  }
  uint32_t random(uint32_t n) {
    rng = rng * 1103515245u + 12345u;
    return (rng >> 16) % n;
  }
  uint32_t now(int i) const { return t + node[i].clock; }
  bool charged(const Node &n) const { return n.rx->state() == RxState::Armed && n.wasArmed && t - n.armedAt >= CHARGE_MS; }

  void send(int from, const std::vector<uint8_t> &bytes, bool ghost = false) {
    OnAir a;
    a.from = from;
    a.start = t;
    a.end = t + proto::airtimeMs(bytes.size(), 9, 125000, 5, 16);
    a.bytes = bytes;
    a.spoilt.assign(node.size(), false);
    for (auto &o : air) {
      for (size_t j = 0; j < node.size(); ++j) {
        if (hears(o.from, j) && hears(from, j)) a.spoilt[j] = o.spoilt[j] = true;
      }
      a.spoilt[o.from] = true;
      if (!ghost) o.spoilt[from] = true;
      collisions++;
    }
    air.push_back(a);
    if (!ghost) {
      node[from].busyUntil = a.end;
      node[from].sent++;
      if (record) recorded.push_back(bytes);
    }
  }
  void send(int from, const Packet &p) {
    uint8_t buf[proto::MAX_PACKET];
    size_t n = proto::encode(p, kKey, buf, sizeof buf);
    TEST_ASSERT_TRUE(n > 0);
    helperSends += p.passedOn;
    send(from, std::vector<uint8_t>(buf, buf + n));
  }
  void receive(int i, const OnAir &a) {
    Packet p;
    if (proto::decode(a.bytes.data(), a.bytes.size(), kKit, kKey, p) != proto::DecodeError::Ok) return;
    if (i == 0) {
      remote->onPacket(p, -96, 5.0f, now(0));
      return;
    }
    Node &n = node[i];
    RxInfo in{now(i), -95, 6.0f, 3900};
    in.charged = charged(n);
    Reply r = n.rx->onPacket(p, in);
    if (r.valid) n.queued = r;
  }
  void step() {
    std::vector<OnAir> done;
    for (size_t k = 0; k < air.size();) {
      if (air[k].end == t) {
        done.push_back(air[k]);
        air.erase(air.begin() + k);
      } else {
        ++k;
      }
    }
    for (auto &a : done)
      for (size_t j = 0; j < node.size(); ++j)
        if ((int)j != a.from && !node[j].dead && !a.spoilt[j] && node[j].busyUntil <= t && hears(a.from, j) &&
            (int)random(100) >= lossPercent)
          receive(j, a);
    for (size_t i = 1; i < node.size(); ++i) {
      Node &n = node[i];
      bool armed = n.rx->state() == RxState::Armed;
      if (armed && !n.wasArmed) n.armedAt = t;
      n.wasArmed = armed;
      if (n.dead || n.busyUntil > t) continue;
      if (n.rx->tick(now(i))) {
        n.released = true;
        n.releasedAt = t;
        releases++;
        n.busyUntil = t + 80;
        n.queued = n.rx->fired(now(i) + 80, 3950, 3600);
        continue;
      }
      Packet copy;
      if (n.rx->nextPassOn(now(i), copy)) {
        send(i, copy);
      } else if (n.queued.valid && reached(now(i), n.queued.sendAtMs)) {
        n.rx->refresh(n.queued, now(i), charged(n), 0);
        n.queued.valid = false;
        send(i, n.queued.packet);
      }
    }
    Packet p;
    if (node[0].busyUntil <= t && remote->nextTx(now(0), p)) send(0, p);
    if (remote->fireAllowed(now(0))) checkFireIsSafe();
    ++t;
  }
  // Whenever FIRE would work, every target must be armed, charged, and stay armed
  // past the release.
  void checkFireIsSafe() {
    if (t % 25) return;
    for (int i = 0; i < remote->rowCount(); ++i) {
      const ReceiverRow &r = remote->rows()[i];
      if (!r.targeted) continue;
      ReceiverLogic later = *node[r.id].rx;
      TEST_ASSERT_TRUE(charged(node[r.id]) || node[r.id].dead);
      later.tick(now(r.id) + remote->fireLeadMs());
      TEST_ASSERT_EQUAL((int)RxState::Armed, (int)later.state());
    }
  }
  void arm(bool on) { remote->armSwitch(on, now(0)); }
  bool allowed() { return remote->fireAllowed(now(0)); }
  bool fire() { return remote->fireButton(now(0)); }
  void run(uint32_t ms) {
    for (uint32_t end = t + ms; t < end;) step();
  }
  bool runUntil(std::function<bool()> done, uint32_t ms) {
    for (uint32_t end = t + ms; t < end; step())
      if (done()) return true;
    return done();
  }
  bool runUntilAllowed(uint32_t ms) {
    return runUntil([this] { return allowed(); }, ms);
  }
  int armedCount() const {
    int c = 0;
    for (size_t i = 1; i < node.size(); ++i) c += node[i].rx->state() == RxState::Armed;
    return c;
  }
  // The largest difference between release instants; counts who released.
  uint32_t spread(int *count) const {
    uint32_t lo = 0xFFFFFFFF, hi = 0;
    *count = 0;
    for (size_t i = 1; i < node.size(); ++i) {
      if (!node[i].released) continue;
      ++*count;
      if (node[i].releasedAt < lo) lo = node[i].releasedAt;
      if (node[i].releasedAt > hi) hi = node[i].releasedAt;
    }
    return hi - lo;
  }
};

static bool everyone(int, int) { return true; }

// Receivers `first` to `last` and the transmitter don't hear each other. Receivers
// hear each other up to `reach` places away.
static Mesh::Hears shadow(int first, int last, int reach) {
  return [=](int a, int b) {
    if (a == 0 || b == 0) {
      int r = a + b;
      return r < first || r > last;
    }
    return abs(a - b) <= reach;
  };
}

void test_nobody_passes_anything_when_all_hear_direct() {
  Mesh m(19, everyone);
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(8000));
  m.run(60000);
  TEST_ASSERT_EQUAL(3000, m.remote->fireLeadMs());
  TEST_ASSERT_EQUAL(0, m.collisions);
  TEST_ASSERT_TRUE(m.fire());
  m.run(20000);
  int n;
  TEST_ASSERT_TRUE(m.spread(&n) <= 1);
  TEST_ASSERT_EQUAL(19, n);
  TEST_ASSERT_EQUAL(0, m.helperSends);
}

void test_one_blocked_receiver_is_reached_through_a_neighbour() {
  Mesh m(19, shadow(7, 7, 4));
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(20000));
  int via = m.remote->row(7)->via;
  TEST_ASSERT_TRUE(via == 6 || via == 8);
  TEST_ASSERT_EQUAL(0, m.remote->row(6)->via);
  m.run(300000);  // and it stays armed
  TEST_ASSERT_TRUE(m.allowed());
  TEST_ASSERT_TRUE(m.fire());
  m.run(30000);
  int n;
  TEST_ASSERT_TRUE(m.spread(&n) <= 1);
  TEST_ASSERT_EQUAL(19, n);
  TEST_ASSERT_EQUAL((int)Phase::Done, (int)m.remote->phase());
  TEST_ASSERT_EQUAL(19, m.remote->countResult(Result::Fired));  // its FIRED came back as a passed-on STATUS
}

void test_far_end_of_a_long_line_is_reached_through_few_helpers() {
  Mesh m(79, shadow(60, 79, 25));
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(130000));
  bool helper[256] = {};
  int helpers = 0;
  for (int i = 60; i <= 79; ++i) {
    int via = m.remote->row(i)->via;
    TEST_ASSERT_TRUE(via > 0 && via < 60);
    if (!helper[via]) helpers++;
    helper[via] = true;
  }
  TEST_ASSERT_TRUE(helpers <= MAX_HELPERS);
  m.run(300000);
  TEST_ASSERT_TRUE(m.allowed());
  TEST_ASSERT_TRUE(m.fire());
  m.run(60000);
  int n;
  TEST_ASSERT_TRUE(m.spread(&n) <= 1);
  TEST_ASSERT_EQUAL(79, n);
}

void test_arm_off_reaches_a_blocked_receiver_quickly() {
  Mesh m(MAX_RECEIVERS, shadow(30, 34, 6));
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(120000));
  m.run(20000);
  TEST_ASSERT_EQUAL(MAX_RECEIVERS, m.armedCount());
  m.arm(false);
  TEST_ASSERT_TRUE(m.runUntil([&] { return m.armedCount() == 0; }, 4000));
  TEST_ASSERT_TRUE(m.runUntil([&] { return m.remote->phase() == Phase::Idle; }, 60000));
  TEST_ASSERT_EQUAL(0, m.remote->countResult(Result::Failed));  // and each one confirmed it
}

void test_arm_off_while_still_searching_for_a_way() {
  // Whatever moment ARM goes off, nobody is left armed and unreported.
  for (uint32_t off = 200; off < 16000; off += 170) {
    Mesh m(10, shadow(7, 8, 3), 10, off);
    m.arm(true);
    m.run(off);
    m.arm(false);
    TEST_ASSERT_TRUE(m.runUntil([&] { return m.remote->phase() == Phase::Idle; }, 60000));
    for (int i = 1; i <= 10; ++i)
      if (m.node[i].rx->state() == RxState::Armed)
        TEST_ASSERT_EQUAL((int)Result::Failed, (int)m.remote->row(i)->result);
    m.run(125000);
    TEST_ASSERT_EQUAL(0, m.armedCount());
    TEST_ASSERT_EQUAL(0, m.releases);
  }
}

void test_helper_that_stops_working_blocks_fire_until_another_is_found() {
  int blocked = 7, deaf = 0;  // `deaf` stops hearing the transmitter but still hears its neighbours
  Mesh m(19, [&](int a, int b) {
    if (a == 0 || b == 0) return a + b != blocked && a + b != deaf;
    return abs(a - b) <= 4;
  });
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(20000));
  deaf = m.remote->row(7)->via;
  TEST_ASSERT_TRUE(m.runUntil([&] { return !m.allowed(); }, 60000));
  TEST_ASSERT_TRUE(m.runUntil([&] { return m.allowed(); }, 60000));
  TEST_ASSERT_TRUE(m.remote->row(7)->via != deaf);
  TEST_ASSERT_TRUE(m.remote->row(deaf)->via != 0);
  TEST_ASSERT_TRUE(m.remote->row(deaf)->via != 7);
  TEST_ASSERT_TRUE(m.fire());
  m.run(30000);
  int n;
  TEST_ASSERT_TRUE(m.spread(&n) <= 1);
  TEST_ASSERT_EQUAL(19, n);
}

void test_receiver_nobody_can_reach_still_blocks_fire() {
  Mesh m(19, shadow(7, 7, 0));
  m.arm(true);
  TEST_ASSERT_FALSE(m.runUntilAllowed(300000));
  TEST_ASSERT_EQUAL((int)Result::Failed, (int)m.remote->row(7)->result);
  TEST_ASSERT_EQUAL(18, m.remote->countResult(Result::Armed));
}

void test_single_blocked_target() {
  Mesh m(10, shadow(7, 7, 3));
  m.remote->ping(m.now(0));  // the poll at power-up shows who answers direct
  m.run(6000);
  for (int i = 0; i < 7; ++i) m.remote->cycleTarget();
  TEST_ASSERT_EQUAL(7, m.remote->target());
  m.arm(true);
  TEST_ASSERT_TRUE(m.runUntilAllowed(20000));
  TEST_ASSERT_EQUAL(1, m.armedCount());
  TEST_ASSERT_TRUE(m.fire());
  m.run(20000);
  TEST_ASSERT_EQUAL(1, m.releases);
  TEST_ASSERT_TRUE(m.node[7].released);
  TEST_ASSERT_EQUAL((int)Result::Fired, (int)m.remote->row(7)->result);
}

void test_slow_radio_settings_allow_fewer_helpers() {
  int most[13] = {};
  for (int sf = 9; sf <= 12; ++sf) {
    RemoteConfig c;
    c.air = proto::airtimes(sf, 125000, 5, 16);
    most[sf] = RemoteLogic(c, 0).maxHelpers();
  }
  TEST_ASSERT_EQUAL(4, most[9]);
  TEST_ASSERT_EQUAL(2, most[10]);
  TEST_ASSERT_EQUAL(1, most[11]);
  TEST_ASSERT_EQUAL(0, most[12]);
}

static int missedReleases(int receivers, int first, int last, int reach, int loss, int seeds, uint32_t *worstMs) {
  int missed = 0;
  *worstMs = 0;
  for (int seed = 1; seed <= seeds; ++seed) {
    Mesh m(receivers, shadow(first, last, reach), loss, seed);
    m.arm(true);
    TEST_ASSERT_TRUE(m.runUntilAllowed(300000));
    if (m.t > *worstMs) *worstMs = m.t;
    m.run(20000);
    TEST_ASSERT_TRUE(m.runUntilAllowed(100000));
    TEST_ASSERT_TRUE(m.fire());
    m.run(12000);
    int n;
    TEST_ASSERT_TRUE(m.spread(&n) <= 1);  // whoever releases, releases together
    missed += receivers - n;
  }
  return missed;
}

void test_poor_radio_with_helpers() {
  uint32_t worst;
  TEST_ASSERT_TRUE(missedReleases(19, 14, 19, 8, 10, 40, &worst) <= 1);
  TEST_ASSERT_TRUE(missedReleases(79, 60, 79, 25, 10, 6, &worst) <= 1);
}

void test_recordings_never_release_or_unlock_fire() {
  // Someone replays our own packets, old ones, all the time while ARM goes on and off.
  // FIRE is never pressed. step() checks that FIRE is only allowed when it is safe.
  for (uint32_t seed = 1; seed <= 12; ++seed) {
    Mesh m(12, shadow(8, 10, 4), 10, seed);
    m.record = true;
    // A complete release first, so the recordings hold real FIREs and answers.
    m.arm(true);
    TEST_ASSERT_TRUE(m.runUntilAllowed(120000));
    TEST_ASSERT_TRUE(m.fire());
    m.run(20000);
    m.arm(false);
    m.run(15000);
    for (int i = 1; i <= 12; ++i) {
      m.node[i].rx->localReset();
      m.node[i].released = false;
    }
    m.releases = 0;
    size_t old = m.recorded.size();
    bool on = false;
    int unlocked = 0;
    for (int round = 0; round < 800; ++round) {
      if (round % 100 == 0) m.arm(on = !on);
      m.run(100 + m.random(900));
      if (m.random(8) == 0) m.send(m.random(13), m.recorded[m.random(old)], true);
      unlocked += m.allowed();
      if (!on) TEST_ASSERT_FALSE(m.allowed());
    }
    TEST_ASSERT_EQUAL(0, m.releases);
    TEST_ASSERT_TRUE(unlocked > 0);
  }
}

void test_old_armed_answer_does_not_count() {
  RemoteConfig c;
  c.kit = kKit;
  c.receiverCount = 1;
  RemoteLogic m(c, 100);
  ReceiverLogic r(rcfg(1), 0);
  Packet p;
  m.armSwitch(false, 0);
  m.armSwitch(true, 0);
  TEST_ASSERT_TRUE(m.nextTx(0, p));
  Reply armed = r.onPacket(p, at(300));
  m.armSwitch(false, 400);
  m.armSwitch(true, 500);
  m.onPacket(armed.packet, -90, 5, 600);  // answers the ARM before the switch went off
  TEST_ASSERT_TRUE(m.row(1)->result != Result::Armed);
  TEST_ASSERT_TRUE(m.nextTx(700, p));
  m.onPacket(r.onPacket(p, at(1000)).packet, -90, 5, 1300);
  TEST_ASSERT_EQUAL((int)Result::Armed, (int)m.row(1)->result);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_packet_names_who_passes_it_along);
  RUN_TEST(test_passing_arm_along_does_not_arm_the_helper);
  RUN_TEST(test_passing_does_not_keep_the_helper_armed);
  RUN_TEST(test_only_passes_what_it_was_asked_to);
  RUN_TEST(test_newer_message_cancels_a_waiting_copy);
  RUN_TEST(test_passed_on_copy_is_checked_like_a_direct_message);
  RUN_TEST(test_hearing_both_copies_acts_once_and_answers_at_the_same_time);
  RUN_TEST(test_answer_goes_back_once_and_only_if_expected);
  RUN_TEST(test_passed_on_countdown_points_at_the_same_instant);
  RUN_TEST(test_fire_copy_never_overlaps_a_release);
  RUN_TEST(test_fire_for_one_receiver_does_not_release_the_helper);
  RUN_TEST(test_nobody_passes_anything_when_all_hear_direct);
  RUN_TEST(test_one_blocked_receiver_is_reached_through_a_neighbour);
  RUN_TEST(test_far_end_of_a_long_line_is_reached_through_few_helpers);
  RUN_TEST(test_arm_off_reaches_a_blocked_receiver_quickly);
  RUN_TEST(test_arm_off_while_still_searching_for_a_way);
  RUN_TEST(test_helper_that_stops_working_blocks_fire_until_another_is_found);
  RUN_TEST(test_receiver_nobody_can_reach_still_blocks_fire);
  RUN_TEST(test_single_blocked_target);
  RUN_TEST(test_slow_radio_settings_allow_fewer_helpers);
  RUN_TEST(test_poor_radio_with_helpers);
  RUN_TEST(test_recordings_never_release_or_unlock_fire);
  RUN_TEST(test_old_armed_answer_does_not_count);
  return UNITY_END();
}
