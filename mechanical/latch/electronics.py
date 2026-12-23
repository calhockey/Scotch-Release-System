"""Electronics and enclosure around the latch, to size the whole receiver box.

Parts (envelopes only):
- The custom receiver board, hardware/Receiver v0.2 (since 2026-12-23; the box
  was drawn round a Heltec before): outline, holes and part courtyards from
  board_envelope.json, which board_envelope.py reads out of the KiCad file
- 1S LiPo pouch, about 1500 mAh (803450 size): 50 x 34 x 8 mm
- 915 MHz antenna inside the box (Cal, 2026-12-22: nothing outside that can
  snag): Taoglas TI.08.C.0111, a 54.5 x 7 mm stub (868/915 MHz, SMA male,
  39 % efficient with no ground plane). It stands upright in the free strip
  beside the board, on a Taoglas CAB.011 pigtail (U.FL to SMA female
  rear-mount bulkhead, 95 mm of 1.13 coax) whose bulkhead sits in a shelf
  inside the tub. The bulkhead and its stiff crimp-and-heat-shrink tail are in
  line with the antenna, so the whole stack is about 84 mm and the box is
  70 mm tall inside: the antenna's top 15 mm stands in a chimney on the top
  face, closed by a printed cap. Sizes are from the Taoglas drawings

Layout (box hangs from the dogbone, Y up):
- latch at the front; the hook jaw hangs out through a slot in the floor
- board on two M2 standoffs and a peg behind the bulkhead, parts facing the
  back lid, the catch pin's rear boss through its 10 mm hole, USB-C down
  through the floor
- battery in a cradle on the back lid, about 4.6 mm clear of the board's
  mated plugs
- the antenna stands upright in the strip beside the board and battery (core
  y -36..-15, the right of the box as it hangs), 10 mm or more from them and
  about 11 mm behind the solenoid's frame (through the bulkhead)
"""

import json
import os

import cadquery as cq

import params as p

WALL = 2.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# envelopes in latch coordinates (catch pivot at origin, base plate front face z = 0..BASE_T)
BOARD_GAP = 2.5               # bulkhead to the board's front face: the M2 standoffs' height
BOARD_T = 1.6
BOARD_Z = -BOARD_GAP - BOARD_T     # the board's parts side (it faces the back lid)
BOARD_SCREWS = [(-6.3, -12.1), (-17.85, 4.65)]   # M2, 2.2 mm holes
BOARD_PEG = (32.5, -4.3)      # 2.2 mm hole for a printed peg (no metal beside the ESP32's antenna)
LEDS = [(-28.65, 5.33), (-31.65, 5.45)]          # D3 red, D4 green
USB_YZ = (-0.7, BOARD_Z - 1.63)    # centre of the USB-C receptacle; its shell reaches x -34.07
BATT_DIM = (50.0, 34.0, 8.0)

X0, X1 = p.PLATE_X[0] - 3.0, p.PLATE_X[1] + 1.0   # inner box (core coordinates: X1 is the top when it hangs)
Y0, Y1 = p.PLATE_Y[0], p.PLATE_Y[1] + 0.5
BAY_Y0 = -15.0      # where the board and battery start (the box's floor before it hung symmetrically, 2026-12-22):
                    # the receiver board's outline is drawn to these numbers, so they stay put
Z0, Z1 = -25.7, p.STACK_T + 0.5    # back lid's inner face. The custom board could do with 3 mm less, but the
                    # antenna's strip needs the room beside the back-lid bosses, and so do the plugs and leads
BATT_TAPE = 1.0     # foam tape under the battery
BATT = (-21.0, BAY_Y0 + 2.0, Z0 + BATT_TAPE)     # on the back lid

# Antenna inside the box (2026-12-22). Everything here is in core coordinates: the
# antenna's axis runs along core +X (up, as it hangs) at core (y, z) = ANT_YZ.
TOP = p.to_hang((X1 + WALL, 0.0))[1]   # hang y of the outside of the top wall (core right wall)
ANT_YZ = (-28.0, -12.0)    # in the free strip beside the board (core y -36.1..-15), clear of the
                           # back lid's bosses (z <= -17.7) and 1.7 mm in front of a SETBACK 0 lid
ANT_L, ANT_D, ANT_L_TOL = 54.5, 7.0, 3.0     # Taoglas TI.08.C.0111: 54.5 +-3 long, 7 +-1 dia
ANT_HEX = (8.0, 5.0)       # its SMA plug: 8 mm hex, about 5 mm long
SMA_HEX = (8.0, 3.4)       # CAB.011 bulkhead: 8 mm hex, 3.4 thick (the panel seats on it)
SMA_THREAD = (6.35, 11.4)  # 1/4-36 UNS thread, 11.4 long from the hex face, with a flat 5.8 across
SMA_HOLE, SMA_FLAT = 6.5, 5.8
SMA_FERRULE = (3.8, 5.0)   # crimp ferrule behind the hex (length estimated from the drawing)
SMA_TAIL = (2.33, 17.0)    # heat-shrink strain relief, 17 +-5 from the hex's back face: kept straight
SMA_WASHER = (10.2, 0.45)
SMA_NUT = (8.0, 1.8)
SMA_ENGAGE = 4.6           # thread the antenna's coupling nut takes up
CABLE_BEND = 3.9           # under the heat-shrink: 0.3 clear + the 1.13 coax bending away on a 3 mm radius
SHELF_T = 2.0


def shelf_x0():
    """Core x of the underside of the shelf the bulkhead's hex seats against."""
    return X0 + CABLE_BEND + SMA_TAIL[1] + SMA_HEX[1]


def ant_base_x():
    """Core x of the bottom of the antenna's coupling nut, screwed home."""
    return shelf_x0() + SMA_THREAD[1] - SMA_ENGAGE


def ant_tip_x(tol=0.0):
    return ant_base_x() + ANT_L + tol


def _rod(d, x0, h):
    y, z = ANT_YZ
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).circle(d / 2).extrude(h)


def _hex(af, x0, h):
    y, z = ANT_YZ
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).polygon(6, af / 0.866).extrude(h)


def antenna_parts():
    """CAB.011 bulkhead (hex under the shelf, thread up through it, crimp
    ferrule and heat-shrink tail below), washer and nut on top, and the
    TI.08.C.0111 screwed on."""
    y, z = ANT_YZ
    xs = shelf_x0()
    sma = _hex(SMA_HEX[0], xs - SMA_HEX[1], SMA_HEX[1])
    thread = _rod(SMA_THREAD[0], xs, SMA_THREAD[1])
    flat = SMA_FLAT - SMA_HOLE / 2
    thread = thread.cut(box(xs - 1, xs + SMA_THREAD[1] + 1, y - 5, y + 5, z + flat, z + 5))
    sma = sma.union(thread).union(_rod(SMA_FERRULE[0], xs - SMA_HEX[1] - SMA_FERRULE[1], SMA_FERRULE[1]))
    sma = sma.union(_rod(SMA_TAIL[0], xs - SMA_HEX[1] - SMA_TAIL[1], SMA_TAIL[1] - SMA_FERRULE[1]))
    out = [("sma_bulkhead_CAB011", sma, (0.85, 0.7, 0.3))]
    xw = xs + SHELF_T
    nut = _rod(SMA_WASHER[0], xw, SMA_WASHER[1]).union(_hex(SMA_NUT[0], xw + SMA_WASHER[1], SMA_NUT[1]))
    out.append(("sma_nut_washer", nut.cut(_rod(6.4, xw - 1, 5)), (0.85, 0.7, 0.3)))
    xb = ant_base_x()
    ant = _hex(ANT_HEX[0], xb, ANT_HEX[1])
    ant = ant.union(cq.Workplane("YZ", origin=(xb + ANT_HEX[1], 0, 0)).center(y, z).circle(4.0)
                    .workplane(offset=4.0).circle(ANT_D / 2).loft())
    body = _rod(ANT_D, xb + ANT_HEX[1] + 4.0, ANT_L - ANT_HEX[1] - 4.0 - ANT_D / 2)
    body = body.union(cq.Workplane("XY").sphere(ANT_D / 2).translate((xb + ANT_L - ANT_D / 2, y, z)))
    out.append(("antenna_TI.08.C.0111_915MHz", ant.union(body), (0.12, 0.12, 0.13)))
    return out


def envelope():
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "board_envelope.json")))


def board_pcb():
    """The receiver board from its Edge.Cuts outline (board_envelope.json)."""
    segs, holes = [], []
    for k, *pts in envelope()["outline"]:
        if k == "circle":
            (cx, cy), (ex, ey) = pts
            holes.append((cx, cy, ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5))
        else:
            segs.append(pts)
    path = segs.pop(0)
    chain, first = [path], path[0]
    end = path[-1]
    near = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1]) < 0.02
    while segs:
        k = next(i for i, q in enumerate(segs) if near(q[0], end) or near(q[-1], end))
        q = segs.pop(k)
        q = q if near(q[0], end) else q[::-1]
        chain.append(q)
        end = q[-1]
    wp = cq.Workplane("XY").workplane(offset=BOARD_Z).moveTo(*first)
    for q in chain[:-1]:
        wp = wp.lineTo(*q[-1]) if len(q) == 2 else wp.threePointArc(q[1], q[-1])
    q = chain[-1]
    wp = wp.close() if len(q) == 2 else wp.threePointArc(q[1], first).close()
    b = wp.extrude(BOARD_T)
    for x, y in BOARD_SCREWS:
        holes.append((x, y, 1.1))
    for x, y, r in holes:
        b = b.cut(cq.Workplane("XY").workplane(offset=BOARD_Z - 1).center(x, y).circle(r).extrude(BOARD_T + 2))
    return b


def board_parts():
    """(ref, solid, colour) of every fitted part, standing on the board toward the back lid."""
    out = []
    for c in envelope()["parts"]:
        x0, y0, x1, y1 = c["box"]
        r, h = c["ref"], c["h"]
        m = 0.0 if r == "U1" else 0.25
        if r == "J2":      # GCT USB4105: 8.94 wide, 7.35 deep, shell 0.57 past the board's edge
            s = box(-34.07, -26.72, USB_YZ[0] - 4.47, USB_YZ[0] + 4.47, BOARD_Z - 3.26, BOARD_Z)
        elif r == "C19":
            s = cq.Workplane("XY").workplane(offset=BOARD_Z - h).center((x0 + x1) / 2, (y0 + y1) / 2).circle(5.0).extrude(h)
        else:
            s = box(x0 + m, x1 - m, y0 + m, y1 - m, BOARD_Z - h, BOARD_Z)
        col = ((0.75, 0.75, 0.78) if r in ("J2", "U1", "U2") else (0.93, 0.93, 0.9) if r[0] == "J" else
               (0.15, 0.25, 0.6) if r == "C19" else (0.12, 0.12, 0.13))
        out.append((r, s, col))
    return out


def board_screws():
    """Two M2 x 5 cap-head screws into inserts in the standoffs."""
    out = None
    for x, y in BOARD_SCREWS:
        s = (cq.Workplane("XY").workplane(offset=BOARD_Z).center(x, y).circle(0.98).extrude(5.0)
             .union(cq.Workplane("XY").workplane(offset=BOARD_Z - 2.0).center(x, y).circle(1.9).extrude(2.0)))
        out = s if out is None else out.union(s)
    return out


PIPE_D = 2.0        # LED light pipes: 2 mm clear acrylic rod
PIPE_Z = BOARD_Z - 0.8 - 0.6   # inner end, 0.6 mm off the LEDs


def light_pipes():
    out = None
    for x, y in LEDS:
        s = cq.Workplane("XY").workplane(offset=Z0 - WALL).center(x, y).circle(PIPE_D / 2).extrude(PIPE_Z - (Z0 - WALL))
        out = s if out is None else out.union(s)
    return out


def parts():
    out = [("receiver_pcb", board_pcb(), (0.12, 0.35, 0.2))]
    bp = board_parts()
    small = None
    for r, s, c in bp:
        if r in ("U1", "U2", "J2", "J3", "J5", "J6", "C19"):
            out.append((BOARD_NAMES[r], s, c))
        else:
            small = s if small is None else small.add(s)
    out.append(("board_small_parts", cq.Workplane().add(cq.Compound.makeCompound([v for v in small.vals()])), (0.12, 0.12, 0.13)))
    out.append(("board_screws_M2x5", board_screws(), (0.62, 0.64, 0.68)))
    out.append(("led_light_pipes", light_pipes(), (0.85, 0.95, 1.0)))
    x, y, z = BATT
    w, h, t = BATT_DIM
    out.append(("lipo_1500mAh", box(x, x + w, y, y + h, z, z + t).edges("|Z").fillet(2), (0.75, 0.78, 0.82)))
    return out + antenna_parts()


BOARD_NAMES = {"U1": "esp32_s3", "U2": "e22_radio", "J2": "usb_c", "J3": "plug_J3_solenoid_switch", "J5": "plug_J5_battery",
               "J6": "plug_J6_power_switch", "C19": "cap_C19_1000uF"}


def shell():
    outer = box(X0 - WALL, X1 + WALL, Y0 - WALL, Y1 + WALL, Z0 - WALL, Z1 + WALL).edges().fillet(3)
    inner = box(X0, X1, Y0, Y1, Z0, Z1)
    s = outer.cut(inner)
    # mouth for the tape loop in the floor, and the dogbone eye on top
    bx, _ = p.bar_closed()
    w = p.STRIKE_D + 1.5
    s = s.cut(box(bx - w / 2, bx + w / 2, Y0 - WALL - 1, Y0 + 1, p.Z_CATCH - 0.5, p.Z_COVER + 0.5))
    eye = (
        cq.Workplane("XY").box(16, 10, 6).edges("|Z").fillet(4)
        .faces(">Z").workplane().hole(6)
        .translate(((X0 + X1) / 2, Y1 + WALL + 4, (Z0 + Z1) / 2))
    )
    return s.union(eye)


def outer_size():
    return (X1 - X0 + 2 * WALL, Y1 - Y0 + 2 * WALL, Z1 - Z0 + 2 * WALL)


def clearances():
    """Clearances (mm) round the antenna inside the dry bay (core coordinates)."""
    y, z = ANT_YZ
    r = ANT_D / 2 + 0.5           # 7 +-1 mm
    return {
        "antenna to the battery's edge": round(BATT[1] - (y + r), 1),
        "antenna to the board's edge": round(-14.5 - (y + r), 1),
        "antenna to the side wall": round((y - r) - Y0, 1),
        "heat-shrink tail's end above the floor": round(shelf_x0() - SMA_HEX[1] - SMA_TAIL[1] - X0, 1),
        "antenna base, tip (core x)": (round(ant_base_x(), 1), round(ant_tip_x(), 1)),
    }


if __name__ == "__main__":
    print("outer box", [round(v, 1) for v in outer_size()])
    print(clearances())
