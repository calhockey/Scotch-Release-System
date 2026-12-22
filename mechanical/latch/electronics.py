"""Electronics and enclosure around the latch, to size the whole Scotch box.

Parts (envelopes only):
- Heltec WiFi LoRa 32 V4: 51.7 x 25.4 x 10.7 mm (heltec.org)
- 1S LiPo pouch, about 1500 mAh (803450 size): 50 x 34 x 8 mm. The design doc
  estimates about 975 mAh a week with the LNA bypassed
- 915 MHz whip outside: Taoglas TI.92.2113 (half-wave dipole, SMA male,
  hinged, 198 mm, 13 mm dia at the base) on a Taoglas CAB.011 pigtail (U.FL to
  SMA female rear-mount bulkhead, 95 mm of 1.13 coax). The bulkhead's size
  behind the panel is an envelope (9 mm flange, 5 mm body, 7 mm long) until
  the real part is measured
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
- the whip stands up from a turret on the top face, left and at the back,
  behind the dogbone tab: about 30 mm or more from the steel catch, hook and
  pins (the right of the box has the pawl, sear and solenoid)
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

# external whip on an SMA bulkhead through a turret on the top face (hanging). The turret and
# whip are drawn in hang coordinates (Y up) and turned into core coordinates
TOP = p.to_hang((X1 + WALL, 0.0))[1]   # hang y of the outside of the top wall (core right wall)
TURRET_D, TURRET_H, TURRET_CAP, TURRET_BORE = 15.0, 5.0, 3.0, 10.0
SMA_XZ = (p.to_hang((0.0, -5.0))[0], Z0 + 8.0)   # hang x, z: 0.8 mm off the tab's line (core y -5), at the back,
                                                 # between the two top back screw bosses, past the battery's end
SMA_HOLE, SMA_FLAT = 6.5, 5.8   # 1/4-36 UNS thread: 6.5 mm hole with a D-flat 5.8 mm across, so it can't turn
SMA_FLANGE = (9.0, 2.0)         # dia, thick: the bulkhead's flange, under the turret cap
SMA_BODY = (5.0, 7.0)           # dia, long: crimp body behind the flange; the coax leaves its end
SMA_THREAD = 9.5                # 1/4-36 thread from the flange face
WHIP_L, WHIP_BASE_D = 198.0, 13.0


def sma_y():
    """Outer face of the turret cap: the O-ring, washer and nut sit on it."""
    return TOP + TURRET_H


def sma_parts(whip=True):
    """SMA bulkhead (flange under the cap, body inside), O-ring, washer, nut,
    and the whip (its base only when whip is False, to keep renders framed
    on the box)."""
    x, z = SMA_XZ
    yc = sma_y()
    yf = yc - TURRET_CAP                     # flange face, under the cap
    cyl = lambda d, y0, h: cq.Workplane("XZ", origin=(0, y0, 0)).center(x, z).circle(d / 2).extrude(-h)
    hexa = lambda af, y0, h: cq.Workplane("XZ", origin=(0, y0, 0)).center(x, z).polygon(6, af / 0.866).extrude(-h)
    sma = cyl(SMA_FLANGE[0], yf - SMA_FLANGE[1], SMA_FLANGE[1]).union(cyl(SMA_BODY[0], yf - SMA_FLANGE[1] - SMA_BODY[1], SMA_BODY[1]))
    sma = sma.union(cyl(6.35, yf, SMA_THREAD))
    sma = sma.cut(box(x - 5, x + 5, yf, yf + SMA_THREAD + 1, z + SMA_FLAT - SMA_HOLE / 2, z + 5))   # flat on the thread, for the D-hole
    out = [("sma_bulkhead_CAB011", sma, (0.85, 0.7, 0.3))]
    out.append(("sma_oring_6x1.5", cyl(9.0, yc, 1.0).cut(cyl(6.4, yc - 1, 3)), (0.1, 0.1, 0.1)))
    out.append(("sma_nut_washer", cyl(9.5, yc + 1.0, 0.5).union(hexa(8.0, yc + 1.5, 2.0)).cut(cyl(6.4, yc, 5)), (0.85, 0.7, 0.3)))
    yb = yc + 3.5                            # whip's coupling nut down to the bulkhead nut (its envelope covers the thread's end)
    base = cyl(WHIP_BASE_D, yb, 30.0)
    if whip:
        rod = (cq.Workplane("XZ", origin=(0, yb + 30.0, 0)).center(x, z).circle(5.0)
               .workplane(offset=-(WHIP_L - 30.0)).circle(3.0).loft())
        base = base.union(rod)
    out.append(("whip_TI.92.2113_915MHz", base, (0.12, 0.12, 0.13)))
    import latch_model as lm
    return [(n, lm.to_core(s), c) for n, s, c in out]


def parts(whip=True):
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
    # (right of the SMA bulkhead's body, which comes down at the left)
    cap = cq.Workplane("YZ").circle(5.0).extrude(16).translate((CAP_X, ly + 5.5, zc))
    out.append(("cap_1000uF", cap, (0.15, 0.25, 0.6)))
    out.append(("boost_driver_board", box(CAP_X + 20, CAP_X + 35, ly + 0.5, ly + 11.5, zc - 1.5, zc + 1.5), (0.1, 0.45, 0.2)))
    return out + sma_parts(whip)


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
    """Clearances (mm) round the SMA bulkhead's body inside the dry bay (core coordinates)."""
    cy = p.to_core((SMA_XZ[0], TOP))[1]
    r = SMA_BODY[0] / 2
    end = p.to_core((SMA_XZ[0], sma_y() - TURRET_CAP - SMA_FLANGE[1] - SMA_BODY[1]))[0]   # core x of the body's inner end
    return {
        "body's end to the battery's end": round(end - (BATT[0] + BATT_DIM[0]), 1),
        "body to the back screw boss below it": round((cy - r) - (-12.5 + 7.5 / 2), 1),
    }


if __name__ == "__main__":
    print("outer box", [round(v, 1) for v in outer_size()])
    print(clearances())
