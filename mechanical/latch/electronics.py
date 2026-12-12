"""Electronics and enclosure around the latch, to size the whole Scotch box.

Parts (envelopes only):
- Heltec WiFi LoRa 32 V4: 51.7 x 25.4 x 10.7 mm (heltec.org)
- 1S LiPo pouch, about 3000 mAh: 60 x 50 x 10 mm (design doc: ~3000 mAh per receiver)
- 915 MHz flexible PCB antenna, Taoglas FXP895 class: 69.3 x 20 x 0.2 mm on 200 mm U.FL lead
- Boost converter board: about 22 x 17 x 4 mm
- 2200 uF 25 V electrolytic: 12.5 mm dia x 20 mm
- MOSFET driver board: about 15 x 12 x 3 mm

Layout (box hangs from the dogbone, Y up):
- latch at the bottom, the tape loop exits through the bottom
- battery flat behind the latch and the board
- board above the latch; capacitor and boost in front of the board
- antenna stood vertically (vertical polarisation, like a handheld remote held upright)
  on the inside of the left wall, in the front half of the box, at least ~10 mm from
  the battery, the board and the solenoid
"""

import cadquery as cq

import params as p

WALL = 2.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# envelopes in latch coordinates (catch pivot at origin, base plate front face z = 0..BASE_T)
X0, X1 = p.PLATE_X[0] - 10.0, p.PLATE_X[1] + 1.0   # inner box; 10 mm left strip for the antenna
Y0 = p.PLATE_Y[0]
Z0, Z1 = -12.0, p.STACK_T + 0.5                    # battery behind the base plate

BOARD = (p.PLATE_X[0] + 3.0, p.PLATE_Y[1] + 1.5, 0.5)  # x, y, z of lower-left-back corner
BOARD_DIM = (51.7, 25.4, 10.7)
BATT = (-27.0, p.PLATE_Y[0] + 1.0, -11.5)
BATT_DIM = (60.0, 50.0, 10.0)
ANT = (X0 + 1.5, Y0 + 2.0, 8.0)                       # x (wall side), y, z of lower corner
ANT_DIM = (0.2, 69.3, 20.0)
# top of the box: whichever is higher, the board or the vertical antenna
Y1 = max(BOARD[1] + BOARD_DIM[1], ANT[1] + ANT_DIM[1]) + 1.0


def parts():
    out = []
    bx, by, bz = BOARD
    w, h, t = BOARD_DIM
    pcb = box(bx, bx + w, by, by + h, bz, bz + 1.6)
    module = box(bx + 4, bx + 22, by + 4, by + 21, bz + 1.6, bz + 4.5)
    oled = box(bx + 22, bx + 47, by + 2, by + 23, bz + 1.6, bz + t)
    usb = box(bx - 1, bx + 7, by + 8.5, by + 17, bz + 1.6, bz + 4.8)
    out += [("heltec_pcb", pcb, (0.1, 0.1, 0.12)), ("heltec_module", module, (0.7, 0.7, 0.72)),
            ("heltec_oled", oled, (0.05, 0.05, 0.08)), ("usb_c", usb, (0.75, 0.75, 0.78))]
    x, y, z = BATT
    w, h, t = BATT_DIM
    out.append(("lipo_3000mAh", box(x, x + w, y, y + h, z, z + t).edges("|Z").fillet(2), (0.75, 0.78, 0.82)))
    x, y, z = ANT
    w, h, t = ANT_DIM
    out.append(("fpc_antenna_915", box(x, x + 0.4, y, y + h, z, z + t), (0.85, 0.55, 0.1)))
    # capacitor lying along X, boost and driver boards, in front of the Heltec board
    cy = BOARD[1] + 12.0
    cap = cq.Workplane("YZ").circle(6.25).extrude(20).translate((BOARD[0] + 4, cy, BOARD[2] + 11 + 7.5))
    out.append(("cap_2200uF", cap, (0.15, 0.25, 0.6)))
    out.append(("boost_board", box(BOARD[0] + 27, BOARD[0] + 49, cy - 8.5, cy + 8.5, BOARD[2] + 11.5, BOARD[2] + 15.5), (0.1, 0.45, 0.2)))
    out.append(("driver_board", box(BOARD[0] + 27, BOARD[0] + 42, cy - 6, cy + 6, BOARD[2] + 16, BOARD[2] + 19), (0.1, 0.45, 0.2)))
    return out


def shell():
    outer = box(X0 - WALL, X1 + WALL, Y0 - WALL, Y1 + WALL, Z0 - WALL, Z1 + WALL).edges().fillet(3)
    inner = box(X0, X1, Y0, Y1, Z0, Z1)
    s = outer.cut(inner)
    # mouth for the tape loop in the floor, and the dogbone eye on top
    bx, _ = p.bar_closed()
    w = p.STRIKE_D + 1.5
    s = s.cut(box(bx - w / 2, bx + w / 2, Y0 - WALL - 1, Y0 + 1, Z0 + 12, Z1))
    eye = (
        cq.Workplane("XY").box(16, 10, 6).edges("|Z").fillet(4)
        .faces(">Z").workplane().hole(6)
        .translate(((X0 + X1) / 2, Y1 + WALL + 4, (Z0 + Z1) / 2))
    )
    return s.union(eye)


def outer_size():
    return (X1 - X0 + 2 * WALL, Y1 - Y0 + 2 * WALL, Z1 - Z0 + 2 * WALL)


def clearances():
    """Rough antenna clearances (mm) to the nearest metal-ish parts."""
    ax = ANT[0]
    ay0, ay1 = ANT[1], ANT[1] + ANT_DIM[1]
    az0 = ANT[2]
    batt_back = BATT[2] + BATT_DIM[2]
    return {
        "battery (behind)": round(az0 - batt_back, 1),
        "board (beside)": round(BOARD[0] - ax, 1),
        "latch switch / plate edge (beside)": round(p.PLATE_X[0] - ax, 1),
        "solenoid (across the box)": round(p.pawl_tail()[0] - p.SOL_BODY[0] / 2 - ax, 1),
        "antenna span y": (round(ay0, 1), round(ay1, 1)),
    }


if __name__ == "__main__":
    print("outer box", [round(v, 1) for v in outer_size()])
    print(clearances())
