"""Renders of the transmitter housing (PNG, headless).

    python3 render.py
"""

import os

import cadquery as cq
import numpy as np

import electronics as el
import export as ex
import housing as hs
import params as p
from raster import RENDERS
from raster import render as _render


def _rot(sh):
    """Board coords -> as held (landscape): board +Y to the right, +X down."""
    return sh.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90)


def render(parts, path, labels=None, **kw):
    parts = [(n, _rot(s), c, a) for n, s, c, a in parts]
    labels = [(t, (q[1], -q[0], q[2])) for t, q in (labels or [])]
    return _render(parts, path, labels=labels, **kw)


def _v(s):
    return s.val() if hasattr(s, "val") else s


def main():
    shell, lid = _v(hs.shell()), _v(hs.lid())
    inside = [(n, _v(s), c, 1.0) for n, s, c in el.parts()]
    inside.append(("screen_frame", _v(hs.screen_frame()), (0.15, 0.15, 0.17), 1.0))
    fast = [("inserts", _v(hs.inserts()), ex.BRASS, 1.0), ("screws", _v(hs.screws()), ex.STEEL, 1.0)]
    win = ("window", _v(hs.window()), ex.PC, 0.35)
    bung = ("usb_bung", _v(hs.usb_bung()), ex.TPU, 1.0)
    W, H, D = hs.outer_size()
    wx, wy = hs.win_centre()
    zf = p.Z_FRONT_OUT

    closed = [("shell", shell, ex.ASA, 1.0), ("lid", lid, ex.ASA_LID, 1.0), win, bung] + \
        [q for q in inside if q[0] in ("fire_button_cap", "arm_toggle_lever", "power_toggle_lever",
                                       "antenna_915MHz", "sma_bulkhead", "light_pipe", "epaper_active_area")]
    render(closed, os.path.join(RENDERS, "front_iso.png"), view=(-30, 25),
           title=f"Transmitter, landscape, {W:.0f} x {H:.0f} x {D:.0f} mm (without the whip), ASA shell",
           labels=[("e-paper behind UV polycarbonate", (wx + 10, wy + 10, zf)),
                   ("FIRE (guard well)", (p.FIRE_XY[0], p.FIRE_XY[1], zf)),
                   ("ARM toggle (slot well)", (p.ARM_XY[0], p.ARM_XY[1] - 8, zf)),
                   ("status LED light pipe", (p.LED_XY[0], p.LED_XY[1], zf)),
                   ("magnets for sun cover", (p.MAG_XY[1][0], p.MAG_XY[1][1], zf)),
                   ("SMA, 915 MHz whip", (-hs.XO - 30, p.SMA_Y, p.SMA_Z)),
                   ("USB-C + bung", (-hs.XO, p.USB_Y, p.USB_Z)),
                   ("ESP32 antenna end: plastic only", (-10, hs.Y_TOP_O, zf - 4))])
    render(closed, os.path.join(RENDERS, "back_iso.png"), view=(-150, 20),
           title="Back: lid with gasket, 6 x M3 countersunk, power toggle in the bottom end",
           labels=[("USB-C + TPU bung", (-hs.XO, p.USB_Y, p.USB_Z)),
                   ("POWER toggle (recessed)", (hs.X1_O, p.PWR_Y, p.PWR_Z)),
                   ("lanyard hole", (*p.LANYARD_XY, p.Z_BACK_OUT))])

    # shell with the lid off, from the back, and the lid's inside
    open_back = [("shell", shell, ex.ASA, 1.0), win, ("inserts", _v(hs.inserts()), ex.BRASS, 1.0)]
    open_back += [q for q in inside if q[0] != "antenna_915MHz"]
    render(open_back, os.path.join(RENDERS, "back_open.png"), view=(-160, 25), size=(1500, 1400),
           title="Lid off: PCB face down on the bosses, LiPo on its back, lead round the end of the board to J5",
           labels=[("1500 mAh LiPo", (p.BAT_CX, p.BAT_CY + 10, p.Z_BOARD_BACK - 8.5)),
                   ("PCB back (H1-H4 screw holes)", (p.HOLES[0][0], p.HOLES[0][1], -1.6)),
                   ("hook slots", (p.HOOK_X[1], p.IN_TOP, p.Z_BACK_IN + 5)),
                   ("ARM / FIRE / POWER bodies", (p.FIRE_XY[0], p.FIRE_XY[1], -8)),
                   ("deck insert", (p.DECK_BOSSES[0][0], p.DECK_BOSSES[0][1], p.Z_BACK_IN))])
    render([("lid", lid, ex.ASA_LID, 1.0), ("gasket", _v(hs.gasket()), ex.TPU, 1.0)],
           os.path.join(RENDERS, "lid_inside.png"), view=(-25, 40), size=(1300, 1300),
           title="Lid, inside face: standoffs, battery ribs, hooks, gasket groove",
           labels=[("standoff (clamps PCB)", (p.HOLES[1][0], p.HOLES[1][1], p.Z_BOARD_BACK)),
                   ("hooks", (p.HOOK_X[0], p.IN_TOP, p.Z_BACK_IN + p.HOOK_H)),
                   ("1.5 mm silicone cord", (hs.X1_O - 1.25, -20, p.Z_BACK_IN)),
                   ("battery ribs + 1 mm foam", (p.BAT_CX, p.BAT_CY + 25, p.Z_BACK_IN + 2))])

    # inside the shell, from the back, PCB out
    render([("shell", shell, ex.ASA, 1.0), win, ("inserts", _v(hs.inserts()), ex.BRASS, 1.0)] +
           [q for q in inside if q[0].startswith(("fire_button_body", "arm_toggle_body", "power_toggle_body", "sma_bulkhead", "light_pipe"))],
           os.path.join(RENDERS, "shell_inside.png"), view=(180, 10), size=(1600, 1300),
           title="Shell from the back, PCB out: bosses, e-paper light tunnel, wells",
           labels=[("PCB boss + insert", (p.HOLES[1][0], p.HOLES[1][1], 0)),
                   ("e-paper tunnel", (wx, wy - 15, 5.1)),
                   ("lid hook slots", (p.HOOK_X[0], p.IN_TOP, p.Z_BACK_IN + 5)),
                   ("deck screw boss", (p.DECK_BOSSES[1][0], p.DECK_BOSSES[1][1], p.Z_BACK_IN)),
                   ("USB-C", (-p.IN_X, p.USB_Y, p.USB_Z)),
                   ("SMA", (-p.IN_X, p.SMA_Y, p.SMA_Z))])

    # screen frame close-up: shell cut away round the tunnel, from behind
    box = cq.Workplane("XY").box(46, 52, 40).translate((wx, wy - 3, 0)).val()
    near = [(n, s.intersect(box), c, a) for n, s, c, a in
            [("shell", shell, ex.ASA, 1.0), win, ("screen_frame", _v(hs.screen_frame()), (0.15, 0.15, 0.17), 1.0)]]
    g, aa, tail = el.epaper()
    near += [("glass", _v(g), el.EPD, 1.0), ("fpc", _v(tail), (0.75, 0.5, 0.15), 1.0)]
    render(near, os.path.join(RENDERS, "screen_frame.png"), view=(-160, 35), size=(1400, 1200),
           title="Screen frame (black) pressed over the light tunnel, holding the glass by its edges",
           labels=[("frame: crush ribs grip the tunnel", (wx - 17, wy + 8, 7)),
                   ("e-paper glass sits in the pocket", (wx + 5, wy, p.EPD_Z)),
                   ("open side: FPC to J1", (p.EPD_CX, p.EPD_BOT - 1, 3)),
                   ("notch clears J3", (16, 8.5, 6))])

    # front, shell translucent, showing the board and the keep-out
    ant = cq.Workplane("XY").box(p.ANT[2] - p.ANT[0] + 2 * p.KEEP_ANT, p.ANT[3] - p.ANT[1] + p.KEEP_ANT, 0.2) \
        .translate(((p.ANT[0] + p.ANT[2]) / 2, (p.ANT[1] + p.ANT[3]) / 2 - p.KEEP_ANT / 2, 0.05)).val()
    render([("keepout", ant, (1.0, 0.85, 0.3), 0.45)] + [q for q in inside if q[0] not in ("antenna_915MHz",)] + fast +
           [("shell", shell, (0.55, 0.7, 0.85), 0.16)],
           os.path.join(RENDERS, "front_xray.png"), view=(0, 0), size=(1700, 1250),
           title="Front, shell see-through",
           labels=[("ESP32 antenna: 15 mm keep-out", (0, 33, 3)),
                   ("e-paper over E22, FPC to J1", (wx - 6, wy, 5)),
                   ("E22 IPEX pigtail -> SMA", (-p.IN_X + 3, p.SMA_Y, 8)),
                   ("H1", (*p.HOLES[0], 3)), ("H2", (*p.HOLES[1], 3)), ("H3", (*p.HOLES[2], 3)), ("H4", (*p.HOLES[3], 3)),
                   ("J3 ARM/FIRE lead", (18, 8.5, 10)),
                   ("J5 battery, J6 power", (14, -39, 10)),
                   ("ARM", (*p.ARM_XY, 12)), ("FIRE", (*p.FIRE_XY, 12))])

    # section through board y = 0 (window, e-paper, SMA, power toggle), seen from the right end
    cut = cq.Workplane("XY").box(200, 300, 200).translate((0, 150, 0)).val()
    sec = []
    for n, s, c, a in [("shell", shell, ex.ASA, 1.0), ("lid", lid, ex.ASA_LID, 1.0), win] + inside:
        if n in ("antenna_915MHz",):
            continue
        try:
            r = s.cut(cut)
            if r.Volume() > 0.01:
                sec.append((n, r, c, 1.0 if a == 1.0 else 0.6))
        except Exception:
            pass
    render(sec, os.path.join(RENDERS, "section_x0.png"), view=(90, 0), size=(1200, 1300),
           title="Section through the middle, seen from the right end (front face on the left)",
           labels=[("UV PC window", (6, 0, zf)), ("e-paper", (-10, 0, p.EPD_Z + 1)),
                   ("PCB", (-22, 0, -0.8)), ("LiPo", (5, 0, -6)), ("lid + gasket", (20, 0, p.Z_BACK_OUT + 1)),
                   ("SMA", (-hs.XO, 0, p.SMA_Z)), ("POWER toggle", (hs.X1_O - 4, 0, p.PWR_Z)),
                   ("ARM/FIRE deck", (p.DECK_CX, 0, p.Z_FRONT_IN))])


if __name__ == "__main__":
    main()
