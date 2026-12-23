#include "remote_panel.h"

#include <stdio.h>
#include <string.h>

namespace logic {

using proto::RxState;

namespace {
// Three missed polls and a bit.
constexpr uint32_t STALE_MS = 100000;

bool resting(Phase p) { return p == Phase::Idle || p == Phase::Done; }

void volts(char *out, size_t n, uint16_t mv, bool low) {
  unsigned cv = (mv + 5u) / 10;
  snprintf(out, n, "%u.%02uV%s", cv / 100 % 100, cv % 100, low ? "!" : "");
}

int countTargetedResult(const RemoteLogic &remote, Result want) {
  int n = 0;  // rows outside the target keep the result of an earlier round
  for (int i = 0; i < remote.rowCount(); ++i) n += remote.rows()[i].targeted && remote.rows()[i].result == want;
  return n;
}

void buildRow(const ReceiverRow &r, uint32_t nowMs, ScreenText::Row &out) {
  bool silent = r.result == Result::None && (!r.heard || nowMs - r.lastHeardMs > STALE_MS);
  const char *word = rowWord(r);
  if (!strcmp(word, resultName(Result::Pending))) word = "waiting";
  snprintf(out.main, sizeof out.main, "S%u %s", r.id, silent ? "no answer" : word);
  out.detail[0] = 0;
  if (!r.heard || silent) return;
  char v[10];
  volts(v, sizeof v, r.batteryMv, r.lowBattery);
  if (r.via)
    snprintf(out.detail, sizeof out.detail, "%s via S%u", v, r.via);
  else
    snprintf(out.detail, sizeof out.detail, "%s %d", v, r.rssiDown);
}
}  // namespace

// ---- FIRE button ------------------------------------------------------------

FireControl::Event FireControl::update(bool pressed, bool armOn, uint32_t nowMs) {
  Event e = Event::None;
  if (pressed && !down_) {
    down_ = true;
    spent_ = false;
    armOn_ = armOn;
    sinceMs_ = nowMs;
  }
  if (down_ && armOn != armOn_) spent_ = true;
  if (down_ && !spent_ && pressed && nowMs - sinceMs_ >= HOLD_MS) {
    spent_ = true;
    e = armOn_ ? Event::Fire : Event::TargetAll;
  }
  if (!pressed && down_) {
    down_ = false;
    if (!spent_ && !armOn_) e = Event::NextTarget;
  }
  return e;
}

// ---- Lights -----------------------------------------------------------------

Lights panelLights(const RemoteLogic &remote, uint32_t nowMs) {
  switch (remote.phase()) {
    case Phase::Firing: return {nowMs % 200 < 100, false};
    case Phase::Armed:
      if (remote.fireAllowed(nowMs)) return {true, false};
      return {false, nowMs % 500 < 250};
    case Phase::Arming:
    case Phase::Collecting:
    case Phase::Disarming: return {false, nowMs % 500 < 250};
    case Phase::Idle:
    case Phase::Done: break;
  }
  return {false, nowMs % 5000 < 30};
}

// ---- Screen -----------------------------------------------------------------

void buildScreen(const RemoteLogic &remote, const PanelInfo &info, uint32_t nowMs, ScreenText &out) {
  out = ScreenText{};
  Phase phase = remote.phase();
  int targets = remote.countTargeted();
  bool all = remote.target() == TARGET_ALL;

  if (all)
    snprintf(out.target, sizeof out.target, "ALL %d receivers", remote.rowCount());
  else
    snprintf(out.target, sizeof out.target, "ONLY S%u", remote.target());
  if (info.usb)
    snprintf(out.battery, sizeof out.battery, "USB");
  else
    volts(out.battery, sizeof out.battery, info.batteryMv, info.lowBattery);

  out.live = phase != Phase::Idle && phase != Phase::Done;
  const char *head = phaseName(phase);
  switch (phase) {
    case Phase::Idle:
      head = "ARM OFF";
      if (info.armSwitchOn)
        snprintf(out.hint, sizeof out.hint, "Switch ARM off, then on");
      else if (int failed = remote.countResult(Result::Failed))  // never confirmed that it disarmed
        snprintf(out.hint, sizeof out.hint, "%d may still be armed", failed);
      else
        snprintf(out.hint, sizeof out.hint, "Tap FIRE: pick target");
      break;
    case Phase::Arming:
      snprintf(out.hint, sizeof out.hint, "%d of %d confirmed", countTargetedResult(remote, Result::Armed), targets);
      break;
    case Phase::Armed: snprintf(out.hint, sizeof out.hint, "Hold FIRE to release"); break;
    case Phase::Firing: break;  // never drawn: the radio is busy
    case Phase::Collecting:
      head = "FIRED";
      snprintf(out.hint, sizeof out.hint, "Checking each receiver");
      break;
    case Phase::Done: {
      int fired = countTargetedResult(remote, Result::Fired);
      // Fired, not released: a receiver knows that its pin came out, not that it fell.
      head = fired == targets ? "ALL FIRED" : "NOT ALL";
      snprintf(out.hint, sizeof out.hint, "%d/%d fired, check line", fired, targets);
      // One that missed FIRE is still armed until ARM goes off.
      out.live = fired != targets;
      break;
    }
    case Phase::Disarming: snprintf(out.hint, sizeof out.hint, "Waiting for answers"); break;
  }
  if (info.radioError) {
    head = "NO RADIO";
    snprintf(out.hint, sizeof out.hint, "Radio error %d", info.radioError);
  }
  snprintf(out.head, sizeof out.head, "%s", head);

  if (!all) {  // only the target is being asked, so the others' rows would be old
    for (int i = 0; i < remote.rowCount(); ++i)
      if (remote.rows()[i].id == remote.target()) buildRow(remote.rows()[i], nowMs, out.rows[out.rowCount++]);
    return;
  }
  int order[ScreenText::ROWS];
  bool fits = remote.rowCount() <= ScreenText::ROWS;
  int shown = remote.attentionOrder(order, fits ? ScreenText::ROWS : ScreenText::ROWS - 1);
  for (int i = 0; i < shown; ++i) buildRow(remote.rows()[fits ? i : order[i]], nowMs, out.rows[i]);
  out.rowCount = shown;
  if (!fits) {
    ScreenText::Row &last = out.rows[out.rowCount++];
    snprintf(last.main, sizeof last.main, "+%d more", remote.rowCount() - shown);
    if (int failed = remote.countResult(Result::Failed))
      snprintf(last.detail, sizeof last.detail, "%d FAILED", failed);
  }
}

void buildFlatBatteryScreen(uint16_t batteryMv, ScreenText &out) {
  out = ScreenText{};
  snprintf(out.head, sizeof out.head, "FLAT");
  snprintf(out.target, sizeof out.target, "Switched off");
  volts(out.battery, sizeof out.battery, batteryMv, true);
  snprintf(out.hint, sizeof out.hint, "Plug in USB to charge");
}

static bool sameHead(const ScreenText &a, const ScreenText &b) {
  return a.live == b.live && !strcmp(a.head, b.head) && !strcmp(a.target, b.target);
}

static bool sameMain(const ScreenText &a, const ScreenText &b) {
  if (strcmp(a.hint, b.hint) || a.rowCount != b.rowCount) return false;
  for (int i = 0; i < a.rowCount; ++i)
    if (strcmp(a.rows[i].main, b.rows[i].main)) return false;
  return true;
}

static bool sameDetail(const ScreenText &a, const ScreenText &b) {
  if (strcmp(a.battery, b.battery)) return false;
  for (int i = 0; i < a.rowCount; ++i)
    if (strcmp(a.rows[i].detail, b.rows[i].detail)) return false;
  return true;
}

Refresh ScreenScheduler::next(const ScreenText &want, Phase phase, bool radioGap, bool fireDown,
                              uint32_t nowMs) const {
  if (!radioGap || fireDown) return Refresh::None;
  uint32_t since = nowMs - lastMs_;
  if (!valid_) {
    if (failed_ && (!resting(phase) || since < SETTLED_MS)) return Refresh::None;
    return Refresh::Full;
  }
  if (!sameHead(want, shown_)) return Refresh::Partial;
  if (!sameMain(want, shown_)) return since >= MIN_GAP_MS ? Refresh::Partial : Refresh::None;
  if (!sameDetail(want, shown_) && since >= DETAIL_MS) return Refresh::Partial;
  bool due = partials_ >= PARTIALS_BEFORE_FULL || nowMs - lastFullMs_ >= DAY_MS;
  return due && resting(phase) && since >= SETTLED_MS ? Refresh::Full : Refresh::None;
}

void ScreenScheduler::started(Refresh kind, const ScreenText &shown, uint32_t nowMs) {
  shown_ = shown;
  valid_ = true;
  lastMs_ = nowMs;
  if (kind == Refresh::Full) {
    partials_ = 0;
    lastFullMs_ = nowMs;
  } else {
    ++partials_;
  }
}

void ScreenScheduler::failed(uint32_t nowMs) {
  valid_ = false;
  failed_ = true;
  lastMs_ = nowMs;
}

// ---- Flat battery -----------------------------------------------------------

bool BatteryCutoff::update(uint16_t batteryMv, bool usb, bool armSwitchOn, Phase phase) {
  if (batteryMv >= CUTOFF_MV || usb) {
    low_ = 0;
    return false;
  }
  if (low_ < READINGS) ++low_;
  return low_ >= READINGS && !armSwitchOn && phase == Phase::Idle;
}

}  // namespace logic
