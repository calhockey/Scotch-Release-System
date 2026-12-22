"""Electronics and enclosure around the latch, to size the whole Scotch box.

Parts (envelopes only):
- Heltec WiFi LoRa 32 V4: 51.7 x 25.4 x 10.7 mm (heltec.org)
- 1S LiPo pouch, about 1500 mAh (803450 size): 50 x 34 x 8 mm. The design doc
  estimates about 975 mAh a week with the LNA bypassed
- 915 MHz antenna inside the box (Cal, 2026-12-22: nothing outside that can
  snag): Taoglas TI.08.C.0111, a 54.5 x 7 mm stub (868/915 MHz, SMA male,
  39 % efficient with no ground plane). It stands upright in the free strip
  beside the board, on a Taoglas CAB.011 pigtail (U.FL to SMA female
  rear-mount bulkhead, 95 mm of 1.13 coax) whose bulkhead sits in a shelf
  inside the tub. The bulkhead and its stiff crimp-and-heat-shrink tail are in
  line with the antenna, so the whole stack is about 84 mm and the box is
  70 mm tall inside: the antenna's top 15 mm stands in a chimney on the top
  face, closed by a printed cap. Sizes are from the Taoglas drawings
- Boost converter board: about 15 x 11 x 3 mm (TPS61040 class)
- 1000 uF 25 V electrolytic: 10 mm dia x 16 mm
- MOSFET, diode and latch-switch parts on the boost board

Layout (box hangs from the dogbone, Y up):
- latch at the front; the hook jaw hangs out through a slot in the floor
- Heltec flat behind the latch base plate, the cap and boost beside it in the same layer
- battery flat behind the Heltec
- the board sits SETBACK mm behind the bulkhead, clear of the catch pin's rear
  boss (the Heltec has no room for a hole there; a custom board with a hole
  round the boss can sit at SETBACK = 0 and the box gets that much shallower)
- the antenna stands upright in the strip beside the board and battery (core
  y -36..-15, the right of the box as it hangs), 11 to 13 mm from them and
  about 11 mm behind the solenoid's frame (through the bulkhead)
"""

import cadquery as cq

import params as p

WALL = 2.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# envelopes in latch coordinates (catch pivot at origin, base plate front face z = 0..BASE_T)
BOARD_DIM = (51.7, 25.4, 10.7)
BATT_DIM = (50.0, 34.0, 8.0)
SETBACK = p.CATCH_REAR_BOSS   # board behind the catch pin's rear boss (0 for a custom board with a hole round it)

X0, X1 = p.PLATE_X[0] - 3.0, p.PLATE_X[1] + 1.0   # inner box (core coordinates: X1 is the top when it hangs)
Y0, Y1 = p.PLATE_Y[0], p.PLATE_Y[1] + 0.5
BAY_Y0 = -15.0      # where the board and battery start (the box's floor before it hung symmetrically, 2026-12-22):
                    # the receiver board's outline is drawn to these numbers, so they stay put
BOARD = (X0 + 1.5, BAY_Y0 + 1.0, -0.5 - SETBACK - BOARD_DIM[2])   # board behind the bulkhead, OLED facing back, USB-C against the left wall (the floor, hanging)
CAP_X = X0 + 14.5   # left end of the 1000 uF cap, lying along X above the board (boost board right of it)
BATT = (-21.0, BAY_Y0 + 2.0, BOARD[2] - 1.0 - BATT_DIM[2])
Z0, Z1 = BATT[2] - 0.5, p.STACK_T + 0.5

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


def parts():
    out = []
    bx, by, bz = BOARD
    w, h, t = BOARD_DIM
    pcb = box(bx, bx + w, by, by + h, bz + t - 1.6, bz + t)
    module = box(bx + 4, bx + 22, by + 4, by + 21, bz + t - 4.5, bz + t - 1.6)
    oled = box(bx + 22, bx + 47, by + 2, by + 23, bz, bz + t - 1.6)
    usb = box(bx - 1, bx + 7, by + 8.5, by + 17, bz + t - 4.8, bz + t - 1.6)
    out += [("heltec_pcb", pcb, (0.1, 0.1, 0.12)), ("heltec_module", module, (0.7, 0.7, 0.72)),
            ("heltec_oled", oled, (0.05, 0.05, 0.08)), ("usb_c", usb, (0.75, 0.75, 0.78))]
    x, y, z = BATT
    w, h, t = BATT_DIM
    out.append(("lipo_1500mAh", box(x, x + w, y, y + h, z, z + t).edges("|Z").fillet(2), (0.75, 0.78, 0.82)))
    # cap and boost board in the strip above the Heltec, same layer
    ly = BOARD[1] + BOARD_DIM[1] + 1.0
    zc = BOARD[2] + BOARD_DIM[2] / 2
    cap = cq.Workplane("YZ").circle(5.0).extrude(16).translate((CAP_X, ly + 5.5, zc))
    out.append(("cap_1000uF", cap, (0.15, 0.25, 0.6)))
    out.append(("boost_driver_board", box(CAP_X + 20, CAP_X + 35, ly + 0.5, ly + 11.5, zc - 1.5, zc + 1.5), (0.1, 0.45, 0.2)))
    return out + antenna_parts()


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
        "antenna to the board's edge": round(BOARD[1] - (y + r), 1),
        "antenna to the side wall": round((y - r) - Y0, 1),
        "heat-shrink tail's end above the floor": round(shelf_x0() - SMA_HEX[1] - SMA_TAIL[1] - X0, 1),
        "antenna base, tip (core x)": (round(ant_base_x(), 1), round(ant_tip_x(), 1)),
    }


if __name__ == "__main__":
    print("outer box", [round(v, 1) for v in outer_size()])
    print(clearances())
