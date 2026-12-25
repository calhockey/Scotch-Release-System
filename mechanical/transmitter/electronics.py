"""Stand-in solids for everything inside the housing: PCB and its parts
(from pcb_envelope.json), battery, e-paper, switches, SMA bulkhead and antenna,
light pipe. Used for clearance checks and renders, and included in the STEP
so the housing can be edited around them."""

import json
import math
import os

import cadquery as cq

import params as p
from housing import X1_O, XO, _box, _cyl, _rr

HERE = os.path.dirname(os.path.abspath(__file__))

GREEN = (0.12, 0.35, 0.2)
BLACK = (0.12, 0.12, 0.13)
SILVER = (0.72, 0.73, 0.76)
GOLD = (0.83, 0.68, 0.3)
CELL = (0.25, 0.45, 0.75)
EPD = (0.86, 0.86, 0.82)
RED = (0.8, 0.12, 0.1)
WHITE = (0.93, 0.93, 0.9)


def envelope():
    return json.load(open(os.path.join(HERE, "pcb_envelope.json")))["parts"]


def usb_box():
    """USB-C receptacle where the housing assumes it (side edge)."""
    s = p.USB_SIDE
    x_face = s * (p.PCB_W / 2 + 0.3)
    x_back = x_face - s * 7.35
    return _box(min(x_face, x_back), p.USB_Y - 4.47, 0.0, max(x_face, x_back), p.USB_Y + 4.47, 3.26)


def pcb():
    b = _rr(p.PCB_W, p.PCB_H, p.PCB_R, -p.PCB_T, 0.0)
    for x, y in p.HOLES:
        b = b.cut(_cyl(p.HOLE_D, -2, 1, x, y))
    return b


def components():
    """(name, solid, colour) for every footprint on the board."""
    out = []
    for c in envelope():
        if c["ref"].startswith("H"):     # mounting-hole footprints
            continue
        x0, y0, x1, y1 = c["box"]
        # courtyards include margin; shrink a little so bodies look right
        m = 0.25
        col = BLACK
        if c["ref"].startswith(("J3", "J5", "J6")):
            col = WHITE
        elif c["ref"] in ("U1", "J2"):
            col = SILVER
        elif c["ref"] == "U2":
            col = (0.85, 0.85, 0.8)
        elif c["ref"].startswith("TP"):
            col = GOLD
        out.append((c["ref"], _box(x0 + m, y0 + m, 0.0, x1 - m, y1 - m, c["h"]), col))
    return out


def battery():
    return _rr(p.BAT_W, p.BAT_L, 1.0, p.Z_BOARD_BACK - p.BAT_GAP - p.BAT_T,
               p.Z_BOARD_BACK - p.BAT_GAP, p.BAT_CX, p.BAT_CY)


def epaper():
    y0 = p.EPD_BOT
    glass = _box(p.EPD_CX - p.EPD_W / 2, y0, p.EPD_Z, p.EPD_CX + p.EPD_W / 2, y0 + p.EPD_H, p.EPD_Z + p.EPD_T)
    aa = _box(p.EPD_CX - p.EPD_AA / 2, p.EPD_AA_CY - p.EPD_AA / 2, p.EPD_Z + p.EPD_T,
              p.EPD_CX + p.EPD_AA / 2, p.EPD_AA_CY + p.EPD_AA / 2, p.EPD_Z + p.EPD_T + 0.02)
    # FPC tail folding back under the glass into J1
    # (12.5 wide, 14.3 long on the panel drawing), drawn up to J1's mouth
    t, zl, zu = p.EPD_FPC_T, p.EPD_FPC_Z, p.EPD_Z + p.EPD_FPC_T / 2
    j1 = next(c["box"] for c in envelope() if c["ref"] == "J1")[1] + 0.25
    r = (zu - zl) / 2
    yb = (y0 + (j1 + 2.7) - (14.3 - math.pi * r)) / 2     # 2.7 mm goes into J1
    side = (cq.Workplane("YZ").workplane(offset=p.EPD_CX - p.EPD_FPC_W / 2)
            .moveTo(y0, zu + t / 2).lineTo(yb, zu + t / 2)
            .threePointArc((yb - r - t / 2, (zu + zl) / 2), (yb, zl - t / 2))
            .lineTo(j1, zl - t / 2).lineTo(j1, zl + t / 2).lineTo(yb, zl + t / 2)
            .threePointArc((yb - r + t / 2, (zu + zl) / 2), (yb, zu - t / 2))
            .lineTo(y0, zu - t / 2).close())
    tail = side.extrude(p.EPD_FPC_W)
    return glass, aa, tail


def fire_button():
    x, y = p.FIRE_XY
    floor_out = p.Z_FRONT_OUT - p.FIRE_WELL_DEPTH
    floor_in = floor_out - p.FRONT_T
    body = _cyl(12.0, floor_in - (p.FIRE_DEPTH - 4.0), floor_out, x, y)
    nut = _cyl(16.0, floor_in - 2.0, floor_in, x, y)
    lugs = _box(x - 3, y - 1, floor_in - p.FIRE_DEPTH, x + 3, y + 1, floor_in - (p.FIRE_DEPTH - 4.0))
    cap = _cyl(14.0, floor_out, floor_out + 2.2, x, y).union(_cyl(10.0, floor_out + 2.2, floor_out + 3.0, x, y))
    return body.union(nut).union(lugs), cap


def arm_toggle():
    """Sub-mini toggle; body long side and lever throw along X (up/down as held)."""
    x, y = p.ARM_XY
    floor_out = p.Z_FRONT_OUT - p.ARM_WELL[2]
    floor_in = floor_out - p.FRONT_T
    bush = _cyl(6.35, floor_in, floor_out + 2.0, x, y)
    nut = _cyl(10.0, floor_in - 1.5, floor_in, x, y)
    body = _box(x - 6.5, y - 3.9, floor_in - 1.5 - 10.0, x + 6.5, y + 3.9, floor_in - 1.5)
    lugs = _box(x - 5, y - 2.5, floor_in - 16.0, x + 5, y + 2.5, floor_in - 11.5)
    # lever thrown toward -X (up as held = ARMED), 10 mm long, 12 deg
    lever = (cq.Workplane("XY").workplane(offset=floor_out + 2.0).center(x, y).circle(1.6)
             .extrude(10.0).rotate((x, y, floor_out + 2.0), (x, y + 1, floor_out + 2.0), -12))
    return bush.union(nut).union(body).union(lugs), lever


def power_rocker():
    """Snap-in mini rocker in the +X end wall: body inside, bezel + rocker outside."""
    y, z = p.PWR_Y, p.PWR_Z
    fy_, fz_, fd = p.PWR_FLANGE
    x_out = X1_O - fd                     # recess floor (outer face of the panel)
    x_in = x_out - p.PWR_PANEL
    by, bz, bd = p.PWR_BODY
    body = _box(x_in - bd, y - by / 2, z - bz / 2, x_in, y + by / 2, z + bz / 2)
    bezel = _box(x_out, y - (fy_ - 0.6) / 2, z - (fz_ - 0.6) / 2, x_out + 1.2, y + (fy_ - 0.6) / 2, z + (fz_ - 0.6) / 2)
    ry, rz = (fy_ - 3.0) / 2, (fz_ - 2.6) / 2
    rocker = (_box(x_out + 1.2, y - ry, z - rz, x_out + 3.0, y + ry, z + rz)
              .rotate((x_out + 1.2, y, z), (x_out + 1.2, y, z + 1), 8))
    return body, bezel.union(rocker)


def _ycyl(d, y0, y1, x, z):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


def _xcyl(d, x0, x1, y, z):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


# Taoglas CAB.011 pigtail bulkhead (sizes from the Taoglas drawing, as used in
# the receiver model) and the Taoglas TI.08.C.0111 54 mm stub (Cal, 2026-12-23:
# same antenna on both units).
SMA_HEX = (8.0, 3.4)       # bulkhead hex: 8 mm across flats, 3.4 thick, seats on the wall's inside face
SMA_THREAD = (6.35, 11.4)  # 1/4-36 UNS, 11.4 long from the hex face, flat 5.8 across
SMA_FERRULE = (3.8, 5.0)   # crimp ferrule behind the hex
SMA_TAIL = (2.33, 17.0)    # heat-shrink strain relief, 17 +-5 from the hex's back face
SMA_WASHER = (10.2, 0.45)
SMA_NUT = (8.0, 1.8)
SMA_ENGAGE = 4.6           # thread the antenna's coupling nut takes up
ANT_L, ANT_D = 54.5, 7.0    # Taoglas TI.08.C.0111 stub: 54.5 +-3 long, 7 +-1 dia (same as the receiver)
ANT_HEX = (8.0, 5.0)       # its SMA plug: 8 mm hex, about 5 mm long


def sma_stack():
    """Thread left for the antenna after wall, washer and nut (mm)."""
    return SMA_THREAD[1] - p.WALL - SMA_WASHER[1] - SMA_NUT[1]


def _xhex(af, x0, x1, y, z):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).polygon(6, af / 0.866).extrude(x1 - x0)


def sma():
    """CAB.011 rear-mount bulkhead: hex against the inside of the -X wall (top
    face as held), thread out through the D-flat hole, washer and nut
    outside, crimp ferrule and heat-shrink tail inside toward the E22.
    TI.08.C.0111 stub screwed on, standing straight up as held."""
    y, z = p.SMA_Y, p.SMA_Z
    xi, xo = -p.IN_X, -XO                 # inner and outer wall faces (x is -ve upward as held)
    hexb = _xhex(SMA_HEX[0], xi, xi + SMA_HEX[1], y, z)
    thread = _xcyl(SMA_THREAD[0], xi - SMA_THREAD[1], xi, y, z)
    if p.SMA_FLAT:
        flat = p.SMA_FLAT - p.SMA_HOLE / 2
        thread = thread.cut(_box(xi - SMA_THREAD[1] - 1, y - 5, z - 5, xi + 1, y + 5, z - flat))
    ferrule = _xcyl(SMA_FERRULE[0], xi + SMA_HEX[1], xi + SMA_HEX[1] + SMA_FERRULE[1], y, z)
    tail = _xcyl(SMA_TAIL[0], xi + SMA_HEX[1], xi + SMA_HEX[1] + SMA_TAIL[1], y, z)
    body = hexb.union(thread).union(ferrule).union(tail)
    x = xo
    washer = _xcyl(SMA_WASHER[0], x - SMA_WASHER[1], x, y, z)
    x -= SMA_WASHER[1]
    nut = _xhex(SMA_NUT[0], x - SMA_NUT[1], x, y, z)
    hw = washer.union(nut).cut(_xcyl(6.4, xo - 10, xo + 1, y, z))
    # stub: coupling nut seats SMA_ENGAGE down the thread from its end, then
    # the TPEE body straight up as held (-X)
    xb = xi - SMA_THREAD[1] + SMA_ENGAGE
    w = _xhex(ANT_HEX[0], xb - ANT_HEX[1], xb, y, z)
    xk = xb - ANT_HEX[1]
    w = w.union(cq.Workplane("YZ").workplane(offset=xk - 4.0).center(y, z).circle(ANT_D / 2)
                .workplane(offset=4.0).circle(4.0).loft())
    xt = xb - ANT_L + ANT_D / 2
    w = w.union(_xcyl(ANT_D, xt, xk - 4.0, y, z))
    ant = w.union(cq.Workplane("XY").sphere(ANT_D / 2).translate((xt, y, z)))
    return body, hw, ant


def light_pipe():
    x, y = p.LED_XY
    return _cyl(p.LIGHTPIPE_D, 1.6, p.Z_FRONT_OUT, x, y)


def parts():
    """(name, solid, colour) list of everything inside, for STEP and renders."""
    out = [("pcb", pcb(), GREEN)]
    out += components()
    out.append(("lipo_803450_1500mAh", battery(), CELL))
    g, aa, tail = epaper()
    out += [("epaper_glass", g, EPD), ("epaper_active_area", aa, (0.78, 0.78, 0.74)),
            ("epaper_fpc", tail, (0.75, 0.5, 0.15))]
    fb, fc = fire_button()
    out += [("fire_button_body", fb, SILVER), ("fire_button_cap", fc, RED)]
    ab, al = arm_toggle()
    out += [("arm_toggle_body", ab, SILVER), ("arm_toggle_lever", al, SILVER)]
    pb, pl = power_rocker()
    out += [("power_rocker_body", pb, SILVER), ("power_rocker_cap", pl, SILVER)]
    sb, sn, sw = sma()
    out += [("sma_bulkhead_CAB011", sb, GOLD), ("sma_washer_nut", sn, GOLD),
            ("antenna_915MHz", sw, BLACK)]
    out.append(("light_pipe", light_pipe(), (0.85, 0.95, 1.0)))
    return out
