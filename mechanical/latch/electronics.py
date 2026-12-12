"""Electronics and enclosure around the latch, to size the whole Scotch box.

Parts (envelopes only):
- Heltec WiFi LoRa 32 V4: 51.7 x 25.4 x 10.7 mm (heltec.org)
- 1S LiPo pouch, about 1500 mAh (803450 size): 50 x 34 x 8 mm. The design doc
  estimates about 975 mAh a week with the LNA bypassed
- 915 MHz helical (spring) antenna on a U.FL lead: about 6 mm dia x 22 mm
- Boost converter board: about 15 x 11 x 3 mm (TPS61040 class)
- 1000 uF 25 V electrolytic: 10 mm dia x 16 mm
- MOSFET, diode and latch-switch parts on the boost board

Layout (box hangs from the dogbone, Y up):
- latch at the front, the tape loop exits through the floor
- Heltec flat behind the latch base plate, the cap and boost beside it in the same layer
- battery flat behind the Heltec
- antenna upright (vertical polarisation) in a strip left of the latch, in the
  front half of the box, about 10 mm from the board and the latch switch
"""

import cadquery as cq

import params as p

WALL = 2.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# envelopes in latch coordinates (catch pivot at origin, base plate front face z = 0..BASE_T)
BOARD_DIM = (51.7, 25.4, 10.7)
BATT_DIM = (50.0, 34.0, 8.0)
ANT_D, ANT_L = 6.0, 22.0

X0, X1 = p.PLATE_X[0] - 9.0, p.PLATE_X[1] + 1.0   # inner box; 9 mm strip on the left for the antenna
Y0, Y1 = p.PLATE_Y[0], p.PLATE_Y[1] + 0.5
BOARD = (X0 + 1.5, Y0 + 1.0, -0.5 - BOARD_DIM[2])   # board behind the bulkhead, OLED facing back, USB-C against the left wall
BATT = (p.PLATE_X[0] + 1.0, Y0 + 2.0, BOARD[2] - 1.0 - BATT_DIM[2])
Z0, Z1 = BATT[2] - 0.5, p.STACK_T + 0.5
ANT = (X0 + 3.5, Y0 + 7.5, p.Z_COVER - 4.5)                    # centre x, bottom y, centre z (kept below the latch switch)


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
    ax, ay, az = ANT
    coil = cq.Workplane("XZ", origin=(0, ay, 0)).center(ax, az).circle(ANT_D / 2).circle(ANT_D / 2 - 0.8).extrude(-ANT_L)
    base = cq.Workplane("XZ", origin=(0, ay, 0)).center(ax, az).circle(ANT_D / 2 + 0.5).extrude(-2.0)
    out.append(("helical_antenna_915", coil.union(base), (0.85, 0.55, 0.1)))
    # cap and boost board in the strip above the Heltec, same layer
    ly = BOARD[1] + BOARD_DIM[1] + 1.0
    zc = BOARD[2] + BOARD_DIM[2] / 2
    cap = cq.Workplane("YZ").circle(5.0).extrude(16).translate((BOARD[0] + 2, ly + 5.5, zc))
    out.append(("cap_1000uF", cap, (0.15, 0.25, 0.6)))
    out.append(("boost_driver_board", box(BOARD[0] + 22, BOARD[0] + 37, ly + 0.5, ly + 11.5, zc - 1.5, zc + 1.5), (0.1, 0.45, 0.2)))
    return out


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
    """Rough antenna clearances (mm, surface to surface) to the nearest parts."""
    ax, ay, az = ANT
    r = ANT_D / 2
    return {
        "board / battery (behind)": round(az - r - (BOARD[2] + BOARD_DIM[2]), 1),
        "base plate edge (beside, plastic)": round(p.PLATE_X[0] - (ax + r), 1),
        "solenoid (across the box)": round(p.pawl_tail()[0] - p.SOL_BODY[0] / 2 - (ax + r), 1),
        "antenna top y": round(ay + ANT_L, 1),
    }


if __name__ == "__main__":
    print("outer box", [round(v, 1) for v in outer_size()])
    print(clearances())
