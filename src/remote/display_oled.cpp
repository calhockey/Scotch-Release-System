// The Heltec's 128 x 64 OLED.
#include "display.h"

#if !defined(BOARD_SCOTCH_TRANSMITTER)
#include <Arduino.h>
#include <U8g2lib.h>

#include "board.h"

namespace display {

namespace {
U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, pins::OLED_RST, pins::OLED_SCL, pins::OLED_SDA);

const char *targetName(const logic::RemoteLogic &remote, char *buf, size_t n) {
  if (remote.target() == logic::TARGET_ALL) return "ALL";
  snprintf(buf, n, "S%u", remote.target());
  return buf;
}

void draw(uint32_t now, const logic::RemoteLogic &remote) {
  char buf[40], t[8];
  oled.clearBuffer();
  oled.setFont(u8g2_font_6x10_tf);
  const char *phase = logic::phaseName(remote.phase());
  if (remote.phase() == logic::Phase::Armed && remote.fireAllowed(now)) phase = "HOLD FIRE";
  if (remote.phase() == logic::Phase::Firing) {
    snprintf(buf, sizeof buf, "FIRING %.1fs", (int32_t)(remote.releaseAtMs() - now) / 1000.0f);
    phase = buf;
  }
  char head[40];
  snprintf(head, sizeof head, "%s > %s", targetName(remote, t, sizeof t), phase);
  oled.drawStr(0, 9, head);
  if (remote.phase() == logic::Phase::Arming) {
    snprintf(buf, sizeof buf, "%d/%d", remote.countResult(logic::Result::Armed), remote.countTargeted());
    oled.drawStr(98, 9, buf);
  }
  // Five lines fit. With more receivers, show the four that most need attention
  // and a count of all of them.
  constexpr int LINES = 5;
  int order[LINES];
  bool all = remote.rowCount() <= LINES;
  int shown = remote.attentionOrder(order, all ? LINES : LINES - 1);
  if (all)
    for (int i = 0; i < shown; ++i) order[i] = i;  // keep the line order
  for (int i = 0; i < shown; ++i) {
    const logic::ReceiverRow &r = remote.rows()[order[i]];
    const char *word = logic::rowWord(r);
    if (r.heard) {
      unsigned age = (now - r.lastHeardMs) / 1000;
      snprintf(buf, sizeof buf, "S%-2u %-7.7s%4u%c%4d %us", r.id, word, r.batteryMv, r.lowBattery ? '!' : ' ',
               r.rssiDown, age > 999 ? 999 : age);
      if (r.via)  // the signal column gives way to who passes its messages along
        snprintf(buf, sizeof buf, "S%-2u %-7.7s%4u%c>S%-2u %us", r.id, word, r.batteryMv, r.lowBattery ? '!' : ' ',
                 r.via, age > 999 ? 999 : age);
    } else {
      snprintf(buf, sizeof buf, "S%-2u %-7.7s not heard", r.id, word);
    }
    oled.drawStr(0, 21 + i * 10, buf);
  }
  if (!all) {
    snprintf(buf, sizeof buf, "of %d: %dA %dR %dfail", remote.rowCount(), remote.countState(proto::RxState::Armed),
             remote.countState(proto::RxState::Released), remote.countResult(logic::Result::Failed));
    oled.drawStr(0, 21 + (LINES - 1) * 10, buf);
  }
  oled.sendBuffer();
}
}  // namespace

void begin() {
  board::vext(true);
  delay(20);
  oled.begin();
}

void loop(uint32_t now, const logic::RemoteLogic &remote, const logic::PanelInfo &, bool) {
  static uint32_t lastDraw = 0;
  if (now - lastDraw <= 200) return;
  lastDraw = now;
  draw(now, remote);
}

bool busy() { return false; }
void print() {}

}  // namespace display
#endif
