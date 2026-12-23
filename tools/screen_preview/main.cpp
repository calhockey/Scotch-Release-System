// Draws the transmitter board's e-paper screens on a computer. Run preview.py.
// Uses the firmware's own drawing code and its real transmitter logic, fed by
// pretend receivers.
#include <stdio.h>

#include "epaper_draw.h"

using namespace logic;

namespace {
uint32_t now = 1000;

void reply(RemoteLogic &r, const proto::Packet &asked, uint8_t id, proto::RxState state) {
  proto::Packet p;
  p.type = proto::Type::Status;
  p.src = id;
  p.dst = proto::ADDR_REMOTE;
  p.via = asked.via;
  p.passedOn = asked.via != 0;
  p.seq = asked.seq;
  uint8_t flags = id == 4 ? proto::STATUS_FLAG_LOW_BATTERY : 0;
  proto::put(p, proto::StatusPayload{state, (uint16_t)(id == 4 ? 3460 : 3700 + id * 23 % 400), (int8_t)-90, 20, flags, 5, 120});
  r.onPacket(p, (int16_t)(-71 - id * 3), 5, now);
}

// Runs the round for `ms`; receivers from `silentFrom` up never answer.
void run(RemoteLogic &r, uint32_t ms, int count, int silentFrom, bool armed, bool missFire = false) {
  for (uint32_t end = now + ms; now < end; now += 10) {
    proto::Packet p;
    if (!r.nextTx(now, p) || p.type == proto::Type::Fire) continue;
    auto st = r.phase() == Phase::Collecting ? proto::RxState::Released : armed ? proto::RxState::Armed : proto::RxState::Holding;
    for (int id = 1; id <= count && id < silentFrom; ++id) {
      if (missFire && id == 2 && r.phase() == Phase::Collecting) continue;
      if (p.dst == proto::ADDR_ALL || p.dst == id) reply(r, p, id, st);
    }
  }
}

void save(const char *name, const ScreenText &t) {
  static uint8_t image[epaper::IMAGE_BYTES];
  epaper::draw(t, 3, image);
  char path[200];
  snprintf(path, sizeof path, "%s.pbm", name);
  FILE *f = fopen(path, "wb");
  fprintf(f, "P4\n200 200\n");
  for (uint8_t b : image) fputc((uint8_t)~b, f);
  fclose(f);
}

void save(const char *name, const RemoteLogic &r, bool armOn, uint16_t mv = 3920) {
  PanelInfo info;
  info.batteryMv = mv;
  info.armSwitchOn = armOn;
  ScreenText t;
  buildScreen(r, info, now, t);
  save(name, t);
}

RemoteConfig config(int n) {
  RemoteConfig c;
  c.receiverCount = n;
  for (int i = 0; i < n; ++i) c.receiverIds[i] = (uint8_t)(i + 1);
  return c;
}
}  // namespace

int main() {
  {
    RemoteLogic r(config(5), 0);
    r.armSwitch(false, now);
    r.ping(now);
    run(r, 5000, 5, 99, false);
    save("1_arm_off", r, false);
    for (int i = 0; i < 3; ++i) r.cycleTarget();
    save("2_one_target", r, false);
    r.targetAll();
    r.armSwitch(true, now);
    run(r, 8000, 5, 5, true);
    save("3_arming", r, true);
    run(r, 60000, 5, 99, true);
    save("4_armed", r, true);
    r.fireButton(now);
    while (r.phase() != Phase::Collecting) run(r, 10, 5, 99, true);
    save("5_fired", r, true);
    run(r, 30000, 5, 99, true, true);
    save("6_not_all", r, true);
  }
  {
    RemoteLogic r(config(19), 0);
    r.armSwitch(false, now);
    r.armSwitch(true, now);
    run(r, 60000, 19, 19, true);
    save("7_long_line", r, true);
  }
  ScreenText t;
  buildFlatBatteryScreen(3240, t);
  save("8_flat", t);
}
