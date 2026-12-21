"""Stand-in solids for everything inside the housing: PCB and its parts
(from pcb_envelope.json), battery, e-paper, switches, SMA bulkhead and whip,
light pipe. Used for clearance checks and renders, and included in the STEP
so the housing can be edited around them."""

import json
import math
import os

import cadquery as cq

import params as p
from housing import XO, Y_BOT_O, _box, _cyl, _rr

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
        if c["ref"] == "J2":
            out.append(("J2_usb_c", usb_box(), SILVER))
            continue
        x0, y0, x1, y1 = c["box"]
        # courtyards include margin; shrink a little so bodies look right
        m = 0.25
        col = BLACK
        if c["ref"].startswith(("J3", "J5", "J6")):
            col = WHITE
        elif c["ref"] == "U1":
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
    r = (p.EPD_Z + 0.5) / 2
    fpc = (cq.Workplane("XZ").center(0, 0).moveTo(y0 + 0.01, p.EPD_Z).threePointArc(
        (y0 - r, p.EPD_Z - r), (y0, p.EPD_Z - 2 * r)))
    tail = _box(-4.8, y0 - r - 0.15, 0.6, 4.8, y0 + 0.2, p.EPD_Z + 0.15)
    return glass, aa, tail


def fire_button():
    x, y = p.FIRE_XY
    floor_out = p.Z_FRONT_OUT - p.FIRE_WELL_DEPTH
    floor_in = floor_out - p.FRONT_T
    body = _cyl(12.0, floor_in - 17.0, floor_out, x, y)
    nut = _cyl(16.0, floor_in - 2.0, floor_in, x, y)
    lugs = _box(x - 3, y - 1, floor_in - 21.0, x + 3, y + 1, floor_in - 17.0)
    cap = _cyl(14.0, floor_out, floor_out + 2.2, x, y).union(_cyl(10.0, floor_out + 2.2, floor_out + 3.0, x, y))
    return body.union(nut).union(lugs), cap


def arm_toggle():
    x, y = p.ARM_XY
    floor_out = p.Z_FRONT_OUT - p.ARM_WELL[2]
    floor_in = floor_out - p.FRONT_T
    bush = _cyl(6.35, floor_in, floor_out + 2.0, x, y)
    nut = _cyl(10.0, floor_in - 1.5, floor_in, x, y)
    body = _box(x - 3.9, y - 6.5, floor_in - 1.5 - 10.0, x + 3.9, y + 6.5, floor_in - 1.5)
    lugs = _box(x - 2.5, y - 5, floor_in - 16.0, x + 2.5, y + 5, floor_in - 11.5)
    # lever thrown toward the top (ARMED), 10 mm long, 12 deg
    a = math.radians(12)
    lever = (cq.Workplane("XY").workplane(offset=floor_out + 2.0).center(x, y).circle(1.6)
             .extrude(10.0).rotate((x, y, floor_out + 2.0), (x + 1, y, floor_out + 2.0), -12))
    return bush.union(nut).union(body).union(lugs), lever


def power_toggle():
    x, z = p.PWR_X, p.PWR_Z
    floor_out = Y_BOT_O + p.PWR_WELL[2]
    floor_in = floor_out + p.WALL
    wp = cq.Workplane("XZ")
    bush = cq.Workplane("XZ").workplane(offset=-floor_out + 2.0).center(x, z).circle(3.175).extrude(-(-floor_out + 2.0 - -floor_in))
    bush = _ycyl(6.35, floor_out - 2.0, floor_in, x, z)
    nut = _ycyl(10.0, floor_in, floor_in + 1.5, x, z)
    body = _box(x - 3.9, floor_in + 1.5, z - 6.5, x + 3.9, floor_in + 11.5, z + 6.5)
    lugs = _box(x - 2.5, floor_in + 11.5, z - 5, x + 2.5, floor_in + 16.0, z + 5)
    lever = _ycyl(3.2, floor_out - 2.0 - 8.0, floor_out - 2.0, x, z)
    return bush.union(nut).union(body).union(lugs), lever


def _ycyl(d, y0, y1, x, z):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


def _xcyl(d, x0, x1, y, z):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


def sma():
    """Bulkhead SMA jack: threaded body through the left wall, nut inside,
    IPEX pigtail exit; outside, a 90-deg swivel whip pointing up."""
    y, z = p.SMA_Y, p.SMA_Z
    xi = -p.IN_X
    body = _xcyl(6.35, -XO - 7.5, xi + 4.0, y, z)
    nut_in = _xcyl(9.0, xi, xi + 2.0, y, z)
    back = _xcyl(5.0, xi + 4.0, xi + 9.0, y, z)
    whip_knuckle = _xcyl(10.0, -XO - 20.0, -XO - 7.5, y, z)
    whip = (cq.Workplane("XZ").workplane(offset=-(y + 4)).center(-XO - 14.0, z).circle(5.0).extrude(-60.0))
    return body.union(nut_in).union(back), whip_knuckle.union(whip)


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
    pb, pl = power_toggle()
    out += [("power_toggle_body", pb, SILVER), ("power_toggle_lever", pl, SILVER)]
    sb, sw = sma()
    out += [("sma_bulkhead", sb, GOLD), ("antenna_915MHz", sw, BLACK)]
    out.append(("light_pipe", light_pipe(), (0.85, 0.95, 1.0)))
    return out
