// The custom transmitter board's e-paper screen.
#include "display.h"

#if defined(BOARD_SCOTCH_TRANSMITTER)
#include <Arduino.h>

#include <utility>

#include "epaper_draw.h"
#include "epaper_panel.h"
#include "link.h"

namespace display {

namespace {
using Status = epaper::Panel::Status;

uint8_t g_buffers[2][epaper::IMAGE_BYTES];
uint8_t *g_shown = g_buffers[0], *g_next = g_buffers[1];
uint8_t g_turns = DEFAULT_TURNS;
bool g_working = true;
bool g_busy = false;
logic::ScreenScheduler g_schedule;

epaper::Panel &panel() {
  static epaper::Panel p(radiolink::bus());
  return p;
}

void failed() {
  if (g_working) Serial.println("SCREEN NOT ANSWERING: check its ribbon in J1. Everything else still works.");
  g_working = false;
  g_schedule.failed(millis());
}

void refresh(logic::Refresh kind, const logic::ScreenText &text) {
  epaper::draw(text, g_turns, g_next);
  if (!panel().start(g_shown, g_next, kind == logic::Refresh::Full)) {
    failed();
    return;
  }
  std::swap(g_shown, g_next);
  g_busy = true;
  g_schedule.started(kind, text, millis());
}

void poll() {
  if (!g_busy) return;
  Status s = panel().poll();
  if (s == Status::Busy) return;
  g_busy = false;
  if (s == Status::Failed) {
    failed();
  } else if (!g_working) {
    g_working = true;
    Serial.println("Screen is back");
  }
}
}  // namespace

void begin() {}  // the pins are set in board::init(), and each refresh wakes the panel

void setRotation(uint8_t turns) {
  g_turns = turns % 4;
  g_schedule = logic::ScreenScheduler();  // draw it again
}

void loop(uint32_t now, const logic::RemoteLogic &remote, const logic::PanelInfo &info, bool fireDown) {
  poll();
  if (g_busy) return;
  logic::ScreenText text;
  logic::buildScreen(remote, info, now, text);
  logic::Refresh kind = g_schedule.next(text, remote.phase(), remote.radioGap(now), fireDown, now);
  if (kind != logic::Refresh::None) refresh(kind, text);
}

bool busy() { return g_busy; }

void showFlatBattery(uint16_t batteryMv) {
  for (int pass = 0; pass < 2; ++pass) {  // whatever is being drawn first, then this
    while (g_busy) {
      poll();
      delay(5);
    }
    if (pass) return;
    logic::ScreenText text;
    logic::buildFlatBatteryScreen(batteryMv, text);
    refresh(logic::Refresh::Full, text);
  }
}

void print() {
  Serial.printf("Screen %s, last refresh took %lu ms\n", g_working ? "working" : "NOT ANSWERING",
                (unsigned long)panel().lastRefreshMs());
}

}  // namespace display
#endif
