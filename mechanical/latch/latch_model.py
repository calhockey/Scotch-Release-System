"""Parametric CadQuery model of the Scotch solenoid latch.

A cargo-hook style release (Cal, 2026-12-13): a stainless hook jaw hangs below
the box and, with a fixed keeper, closes round the two soft shackles that join
two highline sections. The hook's tail carries an 8 mm roller held in a rotary
catch (two 3 mm plates, cabinet-lock profile doubled), the catch is held by a
spring pawl, and a solenoid trips the pawl. The line load opens the hook as
soon as the catch lets go. Nothing is added to the highline.

    python3 latch_model.py           # writes STEP/STL to out/ and PNG renders to renders/

Parameters live in params.py. Geometry is a concept model for checking
proportions and kinematics, not a drawing for manufacture.
"""

import math
import os

import cadquery as cq

import params as p

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


# --------------------------------------------------------------------------- helpers
def rot_z(shape, deg, centre=(0, 0)):
    return shape.rotate((centre[0], centre[1], 0), (centre[0], centre[1], 1), deg)


def to_core(shape):
    """A shape drawn upright in hang coordinates, turned into core coordinates."""
    return rot_z(shape, -p.HANG, p.HOOK_PIVOT)


def to_hang(shape):
    """A shape in core coordinates, turned to hang (as the box hangs, Y up)."""
    return rot_z(shape, p.HANG, p.HOOK_PIVOT)


def slot2d(wp, a, b, w):
    """Stadium (rounded slot) from point a to b, width w, on a workplane."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    return (
        wp.center((ax + bx) / 2, (ay + by) / 2)
        .transformed(rotate=(0, 0, ang))
        .slot2D(L + w, w)
    )


def convex_hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]


# --------------------------------------------------------------------------- parts
def base_plate():
    x0, x1 = p.PLATE_X
    y0, y1 = p.PLATE_Y
    plate = (
        cq.Workplane("XY")
        .center((x0 + x1) / 2, (y0 + y1) / 2)
        .rect(x1 - x0, y1 - y0)
        .extrude(p.BASE_T)
        .edges("|Z")
        .fillet(3)
    )
    # pivots and dogbone hole
    px, py = p.pawl_pivot()
    plate = plate.cut(cq.Workplane("XY").center(px, py).circle(1.6).extrude(p.BASE_T))
    plate = plate.cut(cq.Workplane("XY").circle(p.CATCH_PIN_D / 2 + 0.05).extrude(p.BASE_T))
    return plate.cut(cq.Workplane("XY").center(*p.HOOK_PIVOT).circle(2.05).extrude(p.BASE_T))


def throat(z0):
    """Fixed throat (fishmouth): a vertical slot from the bottom edge up to
    the latched toggle position. The toggle ends ride in it, so the toggle
    can only move up and down; it is trapped where the throat crosses the
    catch slot until the catch turns."""
    bx, by = p.bar_closed()
    wp = cq.Workplane("XY").workplane(offset=z0)
    return slot2d(wp, (bx, p.PLATE_Y[0] - 8), (bx, by), p.TOGGLE_D + 0.5).extrude(p.THROAT_D)


def cover_plate():
    x0, x1 = p.PLATE_X
    y0, y1 = p.PLATE_Y
    plate = (
        cq.Workplane("XY").workplane(offset=p.Z_COVER)
        .center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(p.COVER_T)
        .edges("|Z").fillet(3)
    )
    px, py = p.pawl_pivot()
    plate = plate.cut(cq.Workplane("XY").center(px, py).circle(1.6).extrude(p.STACK_T + 1))
    plate = plate.cut(cq.Workplane("XY").circle(p.CATCH_PIN_D / 2 + 0.05).extrude(p.STACK_T + 1))
    plate = plate.cut(cq.Workplane("XY").workplane(offset=p.Z_COVER).circle(p.CSPRING_POCKET_R).extrude(p.CSPRING_POCKET_D))
    return plate.cut(cq.Workplane("XY").center(*p.HOOK_PIVOT).circle(2.05).extrude(p.STACK_T + 1))


HOOK_SLOT_X = (-48.0, -13.4)   # hang x: floor slot the hook's lower arm and jaw swing through (housing.HOOK_SLOT_Y)


def floor_y():
    """Hang y of the box's inner floor (the core left wall)."""
    return p.to_hang((p.PLATE_X[0] - 3.0, 0.0))[1]


def bottom_wall():
    """Floor of the hanging box (render stand-in for the tub's left wall in core
    coordinates), with the slot the hook swings in, plus the keeper. Drawn in
    hang coordinates and turned into core."""
    y0 = floor_y()
    wp = cq.Workplane("XY").workplane(offset=p.BASE_T)
    h = 1.6
    a, b = HOOK_SLOT_X
    x1 = p.to_hang((0.0, p.PLATE_Y[0]))[0] - 3.0
    right = wp.center((b + x1) / 2, y0 + h / 2).rect(x1 - b, h).extrude(p.Z_COVER - p.BASE_T)
    return to_core(right.union(keeper(y0)))


def z_hook():
    return p.Z_CATCH + p.CATCH_T / 2 - p.HOOK_T / 2


KEEPER_TIP_Y = -34.0   # hang y of the keeper finger's tip: its cheeks overlap the jaw's floor (top at -33.0
                       # under the finger) by 1 mm on both sides. It stopped 2.9 mm short of it before 2026-12-23


def keeper(y_floor):
    """Fixed keeper under the floor: a roof over the jaw and a finger down its
    open side, as two cheeks either side of the hook plate (the hook passes
    between them). With the hook shut it closes the jaw into an eye. In hang
    coordinates (y_floor is a hang y); to_core() it for the housing."""
    jx, jy = p.JAW_C
    x_in = jx + p.JAW_RI + 0.8          # finger's inner face, just outside the jaw's inside
    tip = KEEPER_TIP_Y                  # past the jaw floor's top, so the closed jaw has no gap to work a strand out of
    roof_y = jy + p.JAW_RI + 0.3
    pts = [(jx - 1.0, y_floor), (x_in + 5.0, y_floor), (x_in + 5.0, tip), (x_in, tip), (x_in, roof_y), (jx - 1.0, roof_y)]
    prof = lambda z: cq.Workplane("XY").workplane(offset=z).polyline(pts).close()
    z0 = z_hook()
    cheek = 3.5
    a = prof(z0 - 0.4 - cheek).extrude(cheek)
    b = prof(z0 + p.HOOK_T + 0.4).extrude(cheek)
    return a.union(b).edges("|Z").fillet(1.0)


def catch():
    """Rotary catch in its latched pose."""
    bx, by = p.bar_closed()
    r_bar = math.hypot(bx, by)
    th_bar = math.atan2(by, bx)
    w = p.STRIKE_D + 0.6
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    body = wp.circle(p.CATCH_R).extrude(p.CATCH_T)
    # longer lower horn: the part of the catch under the toggle when latched
    # reaches out to HORN_R, so it covers the toggle with margin to spare
    a0, a1 = th_bar, th_bar + math.radians(p.HORN_SPAN)
    horn_pts = [(0, 0)] + [(p.HORN_R * math.cos(a0 + (a1 - a0) * i / 16), p.HORN_R * math.sin(a0 + (a1 - a0) * i / 16)) for i in range(17)]
    body = body.union(wp.polyline(horn_pts).close().extrude(p.CATCH_T).edges("|Z").fillet(1.0))
    # radial slot that captures the bar
    far = (math.cos(th_bar) * (p.CATCH_R + 6), math.sin(th_bar) * (p.CATCH_R + 6))
    near = (math.cos(th_bar) * r_bar, math.sin(th_bar) * r_bar)
    body = body.cut(slot2d(wp, near, far, w).extrude(p.CATCH_T))
    # locking notch: rim cut back by NOTCH_DEPTH from the locking face round to
    # NOTCH_ANGLE + 45. Since the sear stage (2026-12-21) the face is turned
    # back NOTCH_FACE_TILT from radial, so the line load pushes the pawl tip OUT
    # and the sear holds the pawl
    body = body.cut(notch_cut(p.Z_CATCH, p.CATCH_T, 0.0))
    # lobe that presses the latch microswitch when latched
    lobe_a = math.radians(p.LOBE_ANGLE)
    lobe = (
        wp.center(p.CATCH_R * math.cos(lobe_a), p.CATCH_R * math.sin(lobe_a))
        .circle(p.LOBE_R)
        .extrude(p.CATCH_PLATE_T)
    )
    body = body.union(lobe)
    body = body.cut(wp.circle(p.CATCH_PIN_D / 2 + 0.05).extrude(p.CATCH_T))  # 4 mm pivot pin, running fit
    body = body.cut(wp.center(*p.CSPRING_LEG_PLATE).circle(0.5).extrude(p.CATCH_T))  # catch spring leg: 1.0 mm, drilled
    # twin plates (like the cabinet lock's catch, doubled) joined by a hub tube
    # round the pin and one spacer pin: the toggle spans the gap between plates
    gap0, gap1 = p.Z_CATCH + p.CATCH_PLATE_T, p.Z_COVER - p.GAP - p.CATCH_PLATE_T
    body = body.cut(cq.Workplane("XY").workplane(offset=gap0).circle(p.CATCH_R + 6).extrude(gap1 - gap0))
    wg = cq.Workplane("XY").workplane(offset=gap0)
    body = body.union(wg.circle(SLEEVE_OD["hub"] / 2).circle(p.CATCH_PIN_D / 2 + 0.05).extrude(gap1 - gap0))
    body = body.union(wg.center(0, 9.0).circle(1.5).extrude(gap1 - gap0))
    return body


def notch_cut(z0, h, c, floor=None):
    """Solid of the notch, from z0 for h: the region between the locking face
    (moved c mm into the notch) and NOTCH_ANGLE + 45 deg, outside the notch
    floor (radius CATCH_R - NOTCH_DEPTH + floor, or + c)."""
    floor = c if floor is None else floor
    fin, uf, L, nf = p.notch_face()
    a = (fin[0] + c * nf[0], fin[1] + c * nf[1])
    near = (a[0] - 10 * uf[0], a[1] - 10 * uf[1])
    far = (a[0] + (L + 4) * uf[0], a[1] + (L + 4) * uf[1])
    R = math.hypot(*far)
    a0, a1 = math.atan2(far[1], far[0]), math.radians(p.NOTCH_ANGLE + 45)
    pts = [near, far] + [(R * math.cos(a0 + (a1 - a0) * i / 12), R * math.sin(a0 + (a1 - a0) * i / 12)) for i in range(1, 13)] + [(0, 0)]
    wp = cq.Workplane("XY").workplane(offset=z0)
    wedge = wp.polyline(pts).close().extrude(h)
    return wedge.cut(wp.circle(p.CATCH_R - p.NOTCH_DEPTH + floor).extrude(h))


def catch_clearance():
    """The latched catch's outline grown by 0.15 mm (PAWL_FLOOR_CLR at the notch floor), as a solid to cut from the
    pawls: the full rim except in the notch, where only the notch floor is kept,
    so the pawl tip fills the notch and bears on its locking face. (Before
    2026-12-21 the pawls were cut by the whole rim circle, which left the tip
    sitting ON the rim with no engagement at all; Cal spotted it.)"""
    c = 0.15
    rim = cq.Workplane("XY").circle(p.CATCH_R + c).extrude(p.STACK_T)
    rim = rim.cut(notch_cut(0.0, p.STACK_T, c, p.PAWL_FLOOR_CLR))
    # nothing of the tip may lap over the rim past the locking face's outer corner: it landed there
    # after 0.7 deg and kept the unloaded pawl from dropping in far enough to re-arm the sear
    fin, uf, L, nf = p.notch_face()
    at = lambda s, d: (fin[0] + s * uf[0] + d * nf[0], fin[1] + s * uf[1] + d * nf[1])
    lap = cq.Workplane("XY").polyline([at(L - 0.4, c), at(L + 6, c), at(L + 6, -8), at(L - 0.4, -8)]).close().extrude(p.STACK_T)
    return rim.union(lap)


def nose_relief():
    """Thin wedge cut from the pawl tip inboard of the nose point, opening at
    NOSE_RELIEF deg, so the tip bears on the face at the nose and nowhere else."""
    fin, uf, L, nf = p.notch_face()
    nx, ny = p.nose_point()
    n = (nx + 0.15 * nf[0], ny + 0.15 * nf[1])
    back = p._rot((-uf[0], -uf[1]), -p.NOSE_RELIEF)
    pts = [n, (n[0] - 6 * uf[0], n[1] - 6 * uf[1]), (n[0] + 6 * back[0], n[1] + 6 * back[1])]
    return cq.Workplane("XY").polyline(pts).close().extrude(p.STACK_T)


def tip_block(wp):
    """Pawl tip: covers the notch corner; the clearances trim it to shape."""
    E = p.notch_point()
    dx, dy = p.notch_force_dir()
    ang = math.degrees(math.atan2(dy, dx))
    return wp.center(E[0] + 0.6 * dx, E[1] + 0.6 * dy).transformed(rotate=(0, 0, ang)).rect(4.2, p.PAWL_W).extrude(p.PAWL_T)


def lift_clearance():
    """Trim the back of the pawl tip so that, once the pawl has turned
    PAWL_RELEASE_ROT, every part of it is outside the catch rim (+0.1 mm):
    the rim disk seen from the pawl, turned back by the release angle."""
    disk = cq.Workplane("XY").circle(p.CATCH_R + 0.1).extrude(p.STACK_T)
    return rot_z(disk, -p.PAWL_RELEASE_ROT, p.pawl_pivot())


def pawl():
    """Rear pawl in its latched pose: a strut from its pivot to the notch, plus a
    tail with a square end. The sear's roller sits on a ledge cut into the top
    of that end."""
    P = p.pawl_pivot()
    E = p.notch_point()
    dx, dy = p.notch_force_dir()
    T = p.pawl_tail()
    cx, cy = p.tail_corner()
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    arm = slot2d(wp, P, (E[0] + 2.5 * dx, E[1] + 2.5 * dy), p.PAWL_W).extrude(p.PAWL_T)
    tail = slot2d(wp, P, T, p.PAWL_W).extrude(p.PAWL_T)
    tail = tail.union(wp.center((T[0] + cx) / 2, T[1]).rect(cx - T[0], p.PAWL_W).extrude(p.PAWL_T))
    body = arm.union(tail).union(tip_block(wp))
    D = drive_xy()
    body = body.union(wp.center(*D).circle(3.75).extrude(p.PAWL_T))  # boss round the dowel that couples the twin pawls
    body = body.cut(wp.pushPoints([P, D]).circle(1.6).extrude(p.PAWL_T))
    # ledge for the sear roller: from the corner down and in at the ledge angle
    phi, ul, _, _, _ = p.sear_geometry()
    b = (cx - p.LEDGE_L * ul[0], cy - p.LEDGE_L * ul[1])
    ledge = wp.polyline([(cx + 0.5 * ul[0], cy + 0.5 * ul[1]), b, (b[0], cy + 2), (cx + 1, cy + 2)]).close().extrude(p.PAWL_T)
    body = body.cut(ledge)
    # clear the catch by 0.15 mm everywhere, but let the tip drop INTO the notch
    return body.cut(catch_clearance()).cut(lift_clearance()).cut(nose_relief())


def pawl_front():
    """Second pawl, on the front catch plate, so both plates are held at the
    notch. Same arm as the rear pawl, no tail: a 3 mm dowel through both pawls
    makes them turn together. 3 mm hardened stainless, latched pose."""
    P = p.pawl_pivot()
    E = p.notch_point()
    dx, dy = p.notch_force_dir()
    z0 = p.Z_COVER - p.GAP - p.CATCH_PLATE_T
    wp = cq.Workplane("XY").workplane(offset=z0)
    D = drive_xy()
    body = slot2d(wp, P, (E[0] + 2.5 * dx, E[1] + 2.5 * dy), p.PAWL_W).extrude(p.PAWL_T)
    body = body.union(slot2d(wp, P, D, p.PAWL_W).extrude(p.PAWL_T))
    body = body.union(wp.center(*D).circle(3.75).extrude(p.PAWL_T))
    body = body.union(tip_block(wp))
    body = body.cut(wp.pushPoints([P, D]).circle(1.6).extrude(p.PAWL_T))
    return body.cut(catch_clearance()).cut(lift_clearance()).cut(nose_relief())


def drive_xy():
    """The dowel that couples the twin pawls."""
    px, py = p.pawl_pivot()
    return (px + p.MAN_DRIVE_R, py)


def coupling_dowel():
    """3 x 18.5 mm dowel through both pawls (3.2 mm holes), so they turn as one;
    trapped between the bulkhead and the cover."""
    z1 = p.Z_COVER - p.GAP
    return cq.Workplane("XY").workplane(offset=p.Z_CATCH).center(*drive_xy()).circle(1.5).extrude(z1 - p.Z_CATCH)


def sear_dowel_xy():
    return p.SEAR_DOWEL_XY


def trip_pin_xy():
    """The manual lever's trip pin, just under the sear's standing dowel."""
    x, y = p.SEAR_DOWEL_XY
    return (x, y - p.SEAR_DOWEL_D / 2 - 0.3 - 1.5)


def manual_lever():
    """Manual release lever, at rest: 2 mm 420 stainless, flush in the pocket on
    the front cover, turning on the pawl pin. Pull the finger tab (left) DOWN:
    the trip pin on the right arm lifts the sear's standing dowel and trips the
    sear, as the solenoid would. The line load then opens the pawl."""
    import housing as hs
    P = p.pawl_pivot()
    z0 = hs.ZF + p.COVER_T - p.MAN_POCKET_D
    wp = cq.Workplane("XY").workplane(offset=z0)
    tip = (P[0] - p.MAN_L, P[1])
    tp = trip_pin_xy()
    body = slot2d(wp, tip, P, p.MAN_W).extrude(p.MAN_T)
    body = body.union(slot2d(wp, P, tp, 5.2).extrude(p.MAN_T))
    body = body.union(wp.center(*P).circle(4.0).extrude(p.MAN_T))
    body = body.union(wp.center(*tip).circle(4.5).extrude(p.MAN_T))  # finger tab
    body = body.cut(wp.pushPoints([P, tp]).circle(1.55).extrude(p.MAN_T))
    return body.cut(wp.center(*tip).circle(1.6).extrude(p.MAN_T))  # hole for an optional pull cord


def trip_pin():
    """3 x 11 mm dowel pressed in the lever, down through the arc slot in the
    cover to just in front of the solenoid."""
    import housing as hs
    top = hs.ZF + p.COVER_T - p.MAN_POCKET_D + p.MAN_T
    z0 = p.TRIP_PIN_Z0
    return cq.Workplane("XY").workplane(offset=z0).center(*trip_pin_xy()).circle(1.5).extrude(top - z0)


def z_sear():
    return p.Z_CATCH + p.PAWL_T + 0.5


def sear():
    """Sear, latched: 3 mm hardened stainless in front of the rear pawl. Pivot
    below the tail; upper arm over the tail end carries the roller pin; trip arm
    to the left of the roller is pushed up by the plunger (a nub on its lower
    edge); a short stub left of the pivot takes the sear spring's leg; ear to
    the right rests up against the stop block (the load and the sear spring
    both turn it anticlockwise). The push cap comes up between the stub and the
    trip arm."""
    S = p.SEAR_S
    _, _, _, _, Q = p.sear_geometry()
    wp = cq.Workplane("XY").workplane(offset=z_sear())
    y0, y1 = p.SEAR_ARM_Y
    sy0 = p.SEAR_STOP_Y0
    body = wp.center(*S).circle(3.2).extrude(p.SEAR_T)
    body = body.union(slot2d(wp, S, Q, 5.0).extrude(p.SEAR_T))
    body = body.union(wp.center(*Q).circle(2.8).extrude(p.SEAR_T))
    arm = wp.center((p.SEAR_ARM_X0 + Q[0]) / 2, (y0 + y1) / 2).rect(Q[0] - p.SEAR_ARM_X0, y1 - y0).extrude(p.SEAR_T).edges("|Z").fillet(1.0)
    body = body.union(arm.cut(wp.polyline([(p.SEAR_ARM_X0 - 1, y1 - 1.6), (p.SEAR_ARM_X0 + 1.6, y1 + 1), (p.SEAR_ARM_X0 - 1, y1 + 1)]).close().extrude(p.SEAR_T)))  # corner off, clear of the top wall
    body = body.union(wp.center((p.SEAR_STUB_X0 + S[0]) / 2, sy0 + 2.0).rect(S[0] - p.SEAR_STUB_X0, 4.0).extrude(p.SEAR_T).edges("|Z").fillet(0.6))  # spring stub
    body = body.union(wp.center(S[0] + 2.55, sy0 + 1.45).rect(5.1, 2.9).extrude(p.SEAR_T).edges("|Z").fillet(0.8))  # stop ear
    body = body.union(wp.center(p.SOL_X, p.SEAR_NUB_Y + 1.0).circle(1.0).extrude(p.SEAR_T))  # nub the plunger pushes: keeps the push on the cap's flat
    body = body.cut(wp.center(*S).circle(1.6).extrude(p.SEAR_T))
    body = body.cut(wp.center(*Q).circle(p.SEAR_ROLLER_PIN / 2 - 0.02).extrude(p.SEAR_T))
    body = body.cut(wp.center(*sear_dowel_xy()).circle(p.SEAR_DOWEL_D / 2 - 0.02).extrude(p.SEAR_T))
    return body.cut(wp.center(*sspring_hole_xy()).circle(0.5).extrude(p.SEAR_T))  # sear spring leg


def sspring_hole_xy():
    return (p.SEAR_S[0] - 3.3, p.SEAR_STOP_Y0 + 2.2)


def sear_roller():
    """Roller: a 681X-2Z stainless ball bearing (1.5 bore x 4 OD x 2 wide) on a
    1.5 mm pin pressed into the sear, in the rear pawl's plane, with a 2 mm OD
    spacer tube between it and the sear. The bulkhead under it keeps it on the
    pin. Returns (bearing, pin, spacer)."""
    _, _, _, _, Q = p.sear_geometry()
    z0 = p.Z_CATCH + 0.1
    zs = z_sear()
    roller = cq.Workplane("XY").workplane(offset=z0).center(*Q).circle(p.SEAR_ROLLER_D / 2).circle(p.SEAR_ROLLER_PIN / 2 + 0.02).extrude(p.SEAR_ROLLER_W)
    pin = cq.Workplane("XY").workplane(offset=z0).center(*Q).circle(p.SEAR_ROLLER_PIN / 2).extrude(zs + p.SEAR_T - z0)
    zt = z0 + p.SEAR_ROLLER_W + 0.05
    spacer = cq.Workplane("XY").workplane(offset=zt).center(*Q).circle(1.0).circle(p.SEAR_ROLLER_PIN / 2 + 0.03).extrude(zs - 0.05 - zt)
    return roller, pin, spacer


def sear_dowel():
    """2 x 11 mm dowel pressed in the sear's trip arm, standing forward: the
    manual lever's trip pin lifts it."""
    z0 = z_sear()
    return cq.Workplane("XY").workplane(offset=z0).center(*sear_dowel_xy()).circle(p.SEAR_DOWEL_D / 2).extrude(p.SEAR_DOWEL_TOP - z0)


def solenoid():
    """Adafruit 412 (Chaocheng TAU0730TM-14), standing under the sear's trip arm
    with its brass push cap up (core coordinates). Frame 14 wide, 29.7 tall, 17
    front to back, open at the sides; the back plate carries the two mounting
    ears and sits in a pocket in the bulkhead, the front plate is clamped by a
    pad on the front cover. The armature, rod and cap are in plunger(). The
    return spring under the tail's e-clip is not drawn."""
    ax, az = p.SOL_AXIS
    fw, fh, fd = p.SOL_FRAME
    top = p.sol_frame_top()
    bot = top - fh
    t = p.SOL_PLATE_T
    frame = cq.Workplane("XY").workplane(offset=az - fd / 2).center(ax, top - fh / 2).rect(fw, fh).extrude(fd)
    frame = frame.cut(cq.Workplane("XY").workplane(offset=az - fd / 2 + t).center(ax, top - fh / 2).rect(fw + 1, fh - 2 * t).extrude(fd - 2 * t))
    zf = az - fd / 2
    for (hx, hy), side in sol_ears():
        wp = cq.Workplane("XY").workplane(offset=zf)
        x_edge = ax + side * fw / 2
        ear = wp.center(hx, hy).circle(p.SOL_EAR_R).extrude(t)
        ear = ear.union(cq.Workplane("XY").workplane(offset=zf).center((x_edge + hx) / 2, hy).rect(abs(hx - x_edge), 2 * p.SOL_EAR_R).extrude(t))
        ear = ear.cut(cq.Workplane("XY").workplane(offset=zf - 0.1).center(hx, hy).slot2D(p.SOL_EAR_SLOT[1], p.SOL_EAR_SLOT[0], 90).extrude(t + 0.2))
        frame = frame.union(ear)
    coil = (
        cq.Workplane("XZ", origin=(0, top - t, 0))
        .center(ax, az)
        .circle(min(fw, fd) / 2 - 0.8)
        .extrude(fh - 2 * t)
    )
    return frame, coil


def sol_ears():
    """Ear hole centres (x, y) and which side of the frame each is on. The ears
    are on the back plate, so seen from the front the cap-end ear is on the
    right and the head-end ear on the left (the maker's drawing is seen from
    the ear side)."""
    ax = p.SOL_AXIS[0]
    fw, fh, _ = p.SOL_FRAME
    top = p.sol_frame_top()
    return [((ax + fw / 2 + p.SOL_EAR_OFF, top - p.SOL_EAR_CAP), +1),
            ((ax - fw / 2 - p.SOL_EAR_OFF, top - fh + p.SOL_EAR_HEAD), -1)]


def plunger(lift=0.0):
    """Armature, rod and brass cap, lifted `lift` mm from rest. At rest the cap is
    SOL_PREGAP under the nub on the sear's trip arm and SOL_STOP short of closed,
    held there by the stroke spacer; the tail sticks out the bottom with its e-clip."""
    ax, az = p.SOL_AXIS
    top = p.sol_frame_top()
    bot = top - p.SOL_FRAME[1]
    cap_top = p.SEAR_NUB_Y - p.SOL_PREGAP + lift
    cap_bot = cap_top - p.SOL_CAP_L
    y = lambda v: cq.Workplane("XZ", origin=(0, v, 0)).center(ax, az)
    cap = y(cap_top).circle(p.SOL_CAP_D / 2).extrude(p.SOL_CAP_L).edges(">Y").chamfer(0.4)
    rod = y(cap_bot + 0.1).circle(p.SOL_ROD_D / 2).extrude(cap_bot + 0.1 - (top - 4.0))
    tail_out = p.SOL_HEAD_OUT + p.SOL_STOP - lift
    head = y(bot + 3.0).circle(p.SOL_HEAD_D / 2).extrude(3.0 + tail_out)
    clip = cq.Workplane("XZ", origin=(0, bot - tail_out + 2.8, 0)).center(ax, az).rect(p.SOL_CLIP_W, p.SOL_HEAD_D - 1.0).extrude(0.6)
    return cap.union(rod).union(head).union(clip)


def sol_spacer():
    """Stroke spacer: a C-shaped clip on the rod between the frame and the
    pressed-on cap, so the return stroke stops SOL_STOP from closed. It snaps on
    from the front (print it flat, in PETG). Its length is (gap measured with the
    coil energised) - SOL_STOP."""
    ax, az = p.SOL_AXIS
    top = p.sol_frame_top()
    cap_bot = p.SEAR_NUB_Y - p.SOL_PREGAP - p.SOL_CAP_L
    od, bore, mouth = p.SOL_CLIP
    y1, y0 = cap_bot - 0.05, top + 0.05
    c = cq.Workplane("XZ", origin=(0, y1, 0)).center(ax, az).circle(od / 2).circle(bore / 2).extrude(y1 - y0)
    return c.cut(cq.Workplane("XY").box(mouth, y1 - y0 + 2, od, centered=(True, True, False)).translate((ax, (y0 + y1) / 2, az)))


def _wire(a, b, d):
    """Straight length of spring wire from point a to point b (3D)."""
    va, vb = cq.Vector(*a), cq.Vector(*b)
    return cq.Solid.makeCylinder(d / 2, (vb - va).Length, va, (vb - va).normalized())


def _coil(c, R, d, z0, turns):
    return [cq.Solid.makeTorus(R, d / 2, pnt=cq.Vector(c[0], c[1], z0 + d / 2 + d * k)) for k in range(turns)]


def springs():
    """The three torsion springs, latched pose, each a list of solids (coil
    turns plus legs), and where each leg is anchored."""
    import housing as hs
    P = p.pawl_pivot()
    H = p.HOOK_PIVOT
    out = {}
    # pawl spring: moving leg down into the pawl, fixed leg up to the post
    d, R, n = p.PSPRING_WIRE, p.PSPRING_R, p.PSPRING_TURNS
    z0 = p.Z_CATCH + p.PAWL_T + 0.3
    zt = z0 + d * n - d / 2
    s = _coil(P, R, d, z0, n)
    w = lambda a, b: _wire(a, b, d)
    ty = P[1] + p.PAWL_W / 2 + d / 2 + 0.05
    xs = P[0] + math.sqrt(max(R * R - (ty - P[1]) ** 2, 0.0))
    xl = P[0] + p.PSPRING_TAIL_X
    s.append(w((xs, ty, z0 + d / 2), (xl, ty, z0 + d / 2)))
    s.append(w((xl, ty, z0 + d / 2), (xl, ty, p.Z_CATCH + 1.0)))
    s.append(w((P[0], P[1] + R, zt), (P[0], P[1] + p.PSPRING_LEG, zt)))
    out["pawl_spring"] = s
    # hook spring: moving leg radial along the tail then down onto its top edge;
    # fixed leg radial out to the left front screw boss
    d, R, n = p.HSPRING_WIRE, p.HSPRING_R, p.HSPRING_TURNS
    z0 = z_hook() + p.HOOK_T + 0.3
    zt = z0 + d * n - d / 2
    ty = hook_tail_top() + d / 2 + 0.05
    s = _coil(H, R, d, z0, n)
    w = lambda a, b: _wire(a, b, d)
    xl = H[0] + p.HSPRING_TAIL_X
    s.append(w((H[0] + R, ty, z0 + d / 2), (xl, ty, z0 + d / 2)))
    s.append(w((xl, ty, z0 + d / 2), (xl, ty, z_hook() + p.HOOK_T - 2.5)))
    bx, by = hspring_boss_contact()
    s.append(w((H[0] + R * (bx - H[0]) / math.hypot(bx - H[0], by - H[1]), H[1] + R * (by - H[1]) / math.hypot(bx - H[0], by - H[1]), zt), (bx, by, zt)))
    out["hook_spring"] = s
    # catch spring: moving leg back into the front plate, fixed leg out through the cover slot
    d, R, n = p.CSPRING_WIRE, p.CSPRING_R, p.CSPRING_TURNS
    z0 = p.Z_COVER + 0.05
    s = _coil((0, 0), R, d, z0, n)
    w = lambda a, b: _wire(a, b, d)
    lx, ly = p.CSPRING_LEG_PLATE
    s.append(w((lx, ly, p.Z_COVER - p.GAP - 2.0), (lx, ly, z0 + d / 2)))
    s.append(w((R * lx / math.hypot(lx, ly), R * ly / math.hypot(lx, ly), z0 + d / 2), (lx, ly, z0 + d / 2)))
    cx, cy = p.CSPRING_LEG_COVER
    zt = z0 + d * n - d / 2
    s.append(w((0, R, zt), (cx, cy, zt)))
    s.append(w((cx, cy, zt), (cx, cy, hs.ZF + p.COVER_T + 2.0 + 1.0)))
    out["catch_spring"] = s
    # sear spring: on the sear pin in front of the sear, turns the sear shut
    # (anticlockwise). Moving leg into a hole in the trip arm; fixed leg bent
    # up and over, resting on top of the stop block on the right wall
    d, R, n = p.SSPRING_WIRE, p.SSPRING_R, p.SSPRING_TURNS
    S = p.SEAR_S
    z0 = z_sear() + p.SEAR_T + 0.3
    zt = z0 + d * n - d / 2
    s = _coil(S, R, d, z0, n)
    w = lambda a, b: _wire(a, b, d)
    hx, hy = sspring_hole_xy()
    a = math.atan2(hy - S[1], hx - S[0])
    s.append(w((S[0] + R * math.cos(a), S[1] + R * math.sin(a), z0 + d / 2), (hx, hy, z0 + d / 2)))
    s.append(w((hx, hy, z0 + d / 2), (hx, hy, z_sear() + 1.0)))
    import housing as hs
    yb = hs.SEAR_STOP_BOX[3] + d / 2 + 0.02
    a = math.radians(60)
    k = (S[0] + R * math.cos(a), S[1] + R * math.sin(a), zt)
    s.append(w(k, (k[0] + (yb - k[1]) * 0.75, yb, zt)))
    s.append(w((k[0] + (yb - k[1]) * 0.75, yb, zt), (hs.X1 - 0.6, yb, zt)))
    out["sear_spring"] = s
    return out


def hook_tail_top():
    return 4.0   # top edge of the hook tail arm (y), from hook()


def hspring_boss_contact():
    """Where the hook spring's fixed leg touches the left front screw boss.
    The spring pushes the hook clockwise, so this leg is pushed anticlockwise:
    it lies just clockwise of the boss, touching it."""
    import housing as hs
    H = p.HOOK_PIVOT
    bx, by = hs.HOOK_SPRING_BOSS
    dist = math.hypot(bx - H[0], by - H[1])
    a = math.atan2(by - H[1], bx - H[0]) - math.asin((hs.BOSS_D / 2 + p.HSPRING_WIRE / 2) / dist)
    L = math.sqrt(dist ** 2 - (hs.BOSS_D / 2 + p.HSPRING_WIRE / 2) ** 2)
    return (H[0] + L * math.cos(a), H[1] + L * math.sin(a))


def pspring_post_xy():
    """Post on the bulkhead for the pawl spring's fixed leg. The spring pushes
    the pawl clockwise, so the leg is pushed anticlockwise (towards -X)."""
    P = p.pawl_pivot()
    return (P[0] - p.PSPRING_POST_R - p.PSPRING_WIRE / 2, P[1] + p.PSPRING_LEG - 1.2)


def pivots():
    P = p.pawl_pivot()
    return (
        cq.Workplane("XY")
        .pushPoints([(0, 0), P, p.SEAR_S])
        .circle(1.5)
        .extrude(p.STACK_T)
        .union(cq.Workplane("XY").center(*p.HOOK_PIVOT).circle(2.0).extrude(p.STACK_T))
        .union(cq.Workplane("XY").pushPoints([(0, 0), P]).circle(3.0).extrude(-0.8))
    )


SW_RISE = 0.36     # lever tip height at the switch, latched, over its height at the lobe's peak (from the geometry)


def switch_frame():
    """The latch switch's own axes on the bulkhead: the lever's contact point on
    the lobe (latched), u along the switch from its hinge end toward the lever's
    tip, v from its hole line toward the lobe. The lobe comes in from the hinge
    end, so it rides up under the lever."""
    a = math.radians(p.SW_ANGLE)
    r = p.CATCH_R + p.LOBE_R - SW_RISE
    return (r * math.cos(a), r * math.sin(a)), (math.sin(a), -math.cos(a)), (-math.cos(a), -math.sin(a))


def sw_xy(u, v):
    """A point in the switch's axes: u from the contact point, v from the hole line."""
    c, eu, ev = switch_frame()
    h = p.SW_OP - p.SW_OVER
    return (c[0] + u * eu[0] + (v - h) * ev[0], c[1] + u * eu[1] + (v - h) * ev[1])


SW_TIP = 1.0                                   # the lobe bears this far in from the lever's tip
SW_U1 = SW_TIP - 10.8                          # the hinge-end hole (datasheet: 10.8 from the lever's tip)


def switch_holes():
    return [sw_xy(SW_U1, 0.0), sw_xy(SW_U1 + p.SW_HOLES, 0.0)]


def microswitch():
    """Omron D2F-01L (12.7 long, 6.5 tall, 5.8 thick, gold contacts) lying on the
    bulkhead, its lever pressed by the catch's lobe when latched. The lever is
    drawn pressed. Three solder terminals stick out away from the catch."""
    wp = lambda z: cq.Workplane("XY").workplane(offset=z)
    q = lambda u0, u1, v0, v1: [sw_xy(u0, v0), sw_xy(u1, v0), sw_xy(u1, v1), sw_xy(u0, v1)]
    ub = SW_U1 - 3.1                           # hinge end of the body
    z0 = p.BASE_T
    body = wp(z0).polyline(q(ub, ub + 12.7, -1.5, 5.0)).close().extrude(5.8)
    body = body.cut(wp(z0 - 1).pushPoints(switch_holes()).circle(1.05).extrude(8))
    for u in (ub + 1.25, ub + 6.3, ub + 11.4):
        body = body.union(wp(z0 + 2.7).polyline(q(u - 0.45, u + 0.45, -5.2, -1.4)).close().extrude(0.4))
    h = p.SW_OP - p.SW_OVER
    lever = wp(z0 + 1.4).polyline([sw_xy(ub + 1.0, 5.05), sw_xy(ub + 1.0, 5.35), sw_xy(SW_TIP, h), sw_xy(SW_TIP, h - 0.3)]).close().extrude(3.0)
    return body, lever


def switch_screws():
    """Two M2 x 10 pan-head screws and nuts holding the latch switch."""
    out = None
    for x, y in switch_holes():
        z1 = p.BASE_T + 5.8
        s = cq.Workplane("XY").workplane(offset=z1 - 10.0).center(x, y).circle(0.98).extrude(10.0)
        s = s.union(cq.Workplane("XY").workplane(offset=z1).center(x, y).circle(1.9).extrude(1.5))
        a = math.degrees(math.atan2(switch_frame()[2][1], switch_frame()[2][0]))
        nut = cq.Workplane("XY").workplane(offset=0.2).center(x, y).transformed(rotate=(0, 0, a)).polygon(6, 4.0 / 0.866).circle(1.0).extrude(1.6)
        s = s.union(nut)
        out = s if out is None else out.union(s)
    return out


def hook(phi=0.0):
    """Stainless hook in its latched pose, then turned phi deg clockwise
    (open) about its pivot. One 5 mm plate, bent at the pivot like an L: boss
    on the 4 mm pivot pin, tail arm up to the catch (core +x), lower arm down
    through the floor to the jaw (drawn in hang coordinates)."""
    H = p.HOOK_PIVOT
    B = p.bar_closed()
    jx, jy = p.JAW_C
    rm = p.JAW_RI + p.JAW_W / 2
    a0, a1 = (math.radians(a) for a in p.JAW_ARC)
    A = (jx + rm * math.cos(a0), jy + rm * math.sin(a0))   # where the lower arm meets the jaw
    wp = cq.Workplane("XY").workplane(offset=z_hook())
    body = wp.center(*H).circle(5.5).extrude(p.HOOK_T)
    body = body.union(slot2d(wp, H, B, p.HOOK_W).extrude(p.HOOK_T))
    # the lower arm and jaw are drawn upright in hang coordinates, then turned into core
    lower = slot2d(wp, H, A, 7.0).extrude(p.HOOK_T)
    # angular jaw: top bar, back wall, sloped flat floor with a square end
    t = p.JAW_W
    bxi, fy = p.JAW_BACK_X, p.JAW_FLOOR_Y
    k = math.tan(math.radians(p.JAW_FLOOR_RISE))
    fy_end = fy + (p.JAW_END_X - bxi) * k
    y0, y1 = p.JAW_TOP
    jaw = [
        (A[0] + 3.0, y1), (bxi - t + 3.5, y1), (bxi - t, y1 - 3.5),        # top bar, chamfered outer corner
        (bxi - t, fy - t + 3.0), (bxi - t + 3.0, fy - t - (3.0) * k * 0),  # back wall, chamfered foot
        (p.JAW_END_X - 1.5, fy_end - t), (p.JAW_END_X, fy_end - t + 1.5),  # floor underside, chamfered end
        (p.JAW_END_X, fy_end), (bxi + 2.5, fy + 2.5 * k),                  # floor top (the ramp)
        (bxi, fy + 2.5), (bxi, y0), (A[0] + 3.0, y0),                      # back face and top bar underside
    ]
    lower = lower.union(wp.polyline(jaw).close().extrude(p.HOOK_T).edges("|Z").fillet(0.8))  # no sharp edges on the Dyneema
    body = body.union(to_core(lower))
    body = body.cut(wp.pushPoints([H]).circle(2.05).extrude(p.HOOK_T))   # 4 mm pivot pin
    body = body.cut(wp.pushPoints([B]).circle(2.05).extrude(p.HOOK_T))   # 4 mm tail pin
    return rot_z(body, -phi, H)


def tail_roller(phi=0.0):
    """8 mm stainless roller on the hook's 4 mm tail pin, as long as the catch
    is wide: its ends sit in the slots of both catch plates."""
    bx, by = p.bar_closed()
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    r = wp.center(bx, by).circle(p.STRIKE_D / 2).circle(2.0).extrude(p.CATCH_T)
    r = r.cut(cq.Workplane("XY").workplane(offset=z_hook() - 0.2).center(bx, by).circle(p.STRIKE_D / 2 + 1).extrude(p.HOOK_T + 0.4))
    pin = wp.center(bx, by).circle(2.0).extrude(p.CATCH_T)
    return rot_z(r.union(pin), -phi, p.HOOK_PIVOT)


def shackle_on_floor(phi, slide):
    """Shackle bundle slid 'slide' mm along the jaw floor toward the mouth,
    with the hook turned phi deg open (core coordinates)."""
    k = math.radians(p.JAW_FLOOR_RISE)
    sx, sy = _seat_hang()
    sx, sy = p.to_core((sx + slide * math.cos(k), sy + slide * math.sin(k)))
    hx, hy = p.HOOK_PIVOT
    a = -math.radians(phi)
    dx, dy = sx - hx, sy - hy
    return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))


SLIDE_OFF = None  # set below: slide distance at which the bundle leaves the floor end


def _seat_hang():
    w, h = p.SHACKLE_BUNDLE
    k = math.tan(math.radians(p.JAW_FLOOR_RISE))
    sx = p.JAW_BACK_X + w / 2 + 0.3
    return sx, p.JAW_FLOOR_Y + (sx - p.JAW_BACK_X) * k + h / 2 + 0.3


def shackle_seat(phi=0.0):
    """Where the shackle bundle sits in the jaw (core coordinates): resting on
    the bottom of the jaw's inside, turned with the hook."""
    sx, sy = p.to_core(_seat_hang())
    hx, hy = p.HOOK_PIVOT
    a = -math.radians(phi)
    dx, dy = sx - hx, sy - hy
    return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))


def slide_off():
    return p.JAW_END_X - _seat_hang()[0] + p.SHACKLE_BUNDLE[0] / 2


def shackles_and_webbing(centre=None):
    """The highline joint: two soft shackles (shown as one 12 x 8 mm bundle)
    running along the line (Z) through the jaw, joining the end loops of two
    webbing sections. centre is in core coordinates; the bundle and webbing
    lie flat as they hang (drawn in hang coordinates, turned into core)."""
    cx, cy = p.to_hang(centre if centre is not None else shackle_seat(0.0))
    w, h = p.SHACKLE_BUNDLE
    zc = z_hook() + p.HOOK_T / 2
    L = 26.0
    bundle = cq.Workplane("XY").workplane(offset=zc - L / 2).center(cx, cy).slot2D(w, h).extrude(L)
    web_w, web_t = 25.0, 2.0
    a = cq.Workplane("XY").workplane(offset=zc - L / 2 - 45).center(cx, cy).rect(web_w, web_t).extrude(45 + 4)
    b = cq.Workplane("XY").workplane(offset=zc + L / 2 - 4).center(cx, cy).rect(web_w, web_t).extrude(45 + 4)
    return to_core(bundle), to_core(a.edges("|Z").fillet(0.8)), to_core(b.edges("|Z").fillet(0.8))


def sear_follow(pawl_rot, margin=0.3, floor=None):
    """Sear angle (deg clockwise) when its roller rides on the square end of a
    pawl tail turned pawl_rot deg open: the smallest angle that keeps the
    roller clear of the tail (plus margin), never less than floor (default:
    the trip angle). Worked out in 2D on the tail outline."""
    import numpy as np
    P = p.pawl_pivot()
    T = p.pawl_tail()
    cx, cy = p.tail_corner()
    _, ul, _, _, Q = p.sear_geometry()
    S = p.SEAR_S
    r = p.SEAR_ROLLER_D / 2 + margin
    b = (cx - p.LEDGE_L * ul[0], cy - p.LEDGE_L * ul[1])
    poly = [(T[0] - 4, P[1] - p.PAWL_W / 2), (cx, P[1] - p.PAWL_W / 2), (cx, cy), b, (b[0], cy), (T[0] - 4, cy)]

    def rot(pt, deg, c):
        a = math.radians(deg)
        x, y = pt[0] - c[0], pt[1] - c[1]
        return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))

    def seg_dist(q, a, b):
        a, b, q = np.array(a), np.array(b), np.array(q)
        t = np.clip(np.dot(q - a, b - a) / np.dot(b - a, b - a), 0, 1)
        return np.linalg.norm(q - (a + t * (b - a)))

    pts = [rot(v, pawl_rot, P) for v in poly]
    th = p.sear_trip_rot() if floor is None else floor
    while th < 40:
        q = rot(Q, -th, S)
        if min(seg_dist(q, pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))) >= r:
            return th
        th += 0.05
    return th


def sear_rest(pawl_rot):
    """Where the sear spring leaves the sear for a pawl turned pawl_rot deg:
    back on the ledge (0) when the pawl is home, else riding on the tail end.
    This is the re-arm: as the catch comes home the pawl drops into the notch
    and the sear clicks back over the tail."""
    return sear_follow(pawl_rot, margin=-0.02, floor=0.0)


def sear_from_plunger(lift):
    """Sear angle for a plunger lifted lift mm from rest (pushing the nub)."""
    return p.sear_for_lift(lift)


def sear_from_lever(lam):
    """Sear angle when the manual lever is pulled lam deg: the sear's standing
    dowel resting on the lever's trip pin."""
    P, S = p.pawl_pivot(), p.SEAR_S

    def rot(pt, a, c):
        a = math.radians(a)
        x, y = pt[0] - c[0], pt[1] - c[1]
        return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))

    t, th = rot(trip_pin_xy(), lam, P), 0.0
    while th < 40:
        d = rot(sear_dowel_xy(), -th, S)
        if math.hypot(d[0] - t[0], d[1] - t[1]) >= 3.0 or d[1] < t[1]:
            break
        th += 0.05
    return th


def lever_trip_travel():
    """Lever pull (deg) at which the sear trips."""
    lam = 0.0
    while sear_from_lever(lam) < p.sear_trip_rot() and lam < 30:
        lam += 0.05
    return lam


# --------------------------------------------------------------------------- assembly
def build(state="latched", with_cover=False, with_tape=True):
    """Return a list of (name, cq.Shape, rgb, alpha)."""
    released = state == "released"
    phi = p.HOOK_STOP if released else 0.0
    c_rot = p.catch_for_hook(phi)
    pw_rot = p.PAWL_RELEASE_ROT if released else 0.0
    sr_rot = sear_follow(pw_rot) if released else 0.0

    parts = []
    add = lambda n, s, c, a=1.0: parts.append((n, s.val() if hasattr(s, "val") else s, c, a))
    steel = (0.62, 0.64, 0.68)
    add("base_plate", base_plate(), (0.16, 0.17, 0.2))
    add("catch", rot_z(catch(), c_rot), (0.85, 0.42, 0.12))
    add("pawl", rot_z(pawl(), pw_rot, p.pawl_pivot()), (0.18, 0.45, 0.8))
    add("pawl_front", rot_z(pawl_front(), pw_rot, p.pawl_pivot()), (0.18, 0.45, 0.8))
    add("coupling_dowel", rot_z(coupling_dowel(), pw_rot, p.pawl_pivot()), steel)
    add("manual_lever", manual_lever(), (0.85, 0.12, 0.12))
    add("trip_pin", trip_pin(), steel)
    S = p.SEAR_S
    add("sear", rot_z(sear(), -sr_rot, S), (0.2, 0.62, 0.45))
    roller, rpin, rsp = sear_roller()
    add("sear_roller", rot_z(roller, -sr_rot, S), (0.75, 0.76, 0.8))
    add("sear_roller_pin", rot_z(rpin, -sr_rot, S), steel)
    add("sear_roller_spacer", rot_z(rsp, -sr_rot, S), (0.8, 0.65, 0.3))
    add("sear_dowel", rot_z(sear_dowel(), -sr_rot, S), steel)
    add("pivots", pivots(), steel)
    # the leg on the moving part turns with it
    moving = {"pawl_spring": (p.pawl_pivot(), pw_rot, [p.PSPRING_TURNS, p.PSPRING_TURNS + 1]),
              "hook_spring": (p.HOOK_PIVOT, -phi, [p.HSPRING_TURNS, p.HSPRING_TURNS + 1]),
              "catch_spring": ((0, 0), c_rot, [p.CSPRING_TURNS, p.CSPRING_TURNS + 1]),
              "sear_spring": (S, -sr_rot, [p.SSPRING_TURNS, p.SSPRING_TURNS + 1])}
    for name, sol in springs().items():
        c, ang, idx = moving[name]
        sol = [s.rotate(cq.Vector(c[0], c[1], 0), cq.Vector(c[0], c[1], 1), ang) if k in idx and ang else s for k, s in enumerate(sol)]
        add(name, cq.Compound.makeCompound(sol), (0.8, 0.8, 0.82))
    frame, coil = solenoid()
    add("solenoid_frame", frame, steel)
    add("solenoid_coil", coil, (0.15, 0.3, 0.85))
    add("plunger", plunger(0.0), (0.75, 0.76, 0.78))
    add("sol_spacer", sol_spacer(), (0.8, 0.65, 0.3))
    sw, lever = microswitch()
    add("microswitch", sw, (0.1, 0.1, 0.1))
    add("switch_lever", lever, steel)
    add("switch_screws", switch_screws(), steel)
    add("bottom_wall", bottom_wall(), (0.16, 0.17, 0.2))
    add("hook", hook(phi), (0.55, 0.58, 0.64))
    add("tail_roller", tail_roller(phi), (0.75, 0.76, 0.8))
    if with_tape:
        s0 = shackle_seat(0.0)
        d = p.vec_to_core((14.0, -30.0))   # fallen clear, down and away (hang)
        centre = (s0[0] + d[0], s0[1] + d[1]) if released else s0
        bundle, web_a, web_b = shackles_and_webbing(centre)
        add("shackles", bundle, (0.35, 0.37, 0.4))
        add("webbing_a", web_a, (0.93, 0.95, 0.97))
        add("webbing_b", web_b, (0.85, 0.15, 0.2))
    if with_cover:
        add("cover_plate", cover_plate(), (0.6, 0.75, 0.9), 0.25)
    return parts


SLEEVE_OD = {"hub": 6.4, "spacer": 4.5}
SPACER_XY = (0.0, 9.0)


def catch_plates():
    """The catch as printed: two flat 3 mm plates. The hub tube and spacer pin
    of the assembly model become two short printed sleeves on steel dowels
    (the 4 mm catch pin and a 3 mm spacer dowel), which also key the plates
    together. Returned lying flat at z = 0."""
    gap0, gap1 = p.Z_CATCH + p.CATCH_PLATE_T, p.Z_COVER - p.GAP - p.CATCH_PLATE_T
    c = catch()
    big = p.CATCH_R + 8
    box = lambda z0, z1: cq.Workplane("XY").workplane(offset=z0).rect(2 * big, 2 * big).extrude(z1 - z0)
    rear = c.intersect(box(p.Z_CATCH - 1, gap0))
    front = c.intersect(box(gap1, p.Z_CATCH + p.CATCH_T + 1))
    hole = lambda z0, h: cq.Workplane("XY").workplane(offset=z0).center(*SPACER_XY).circle(1.55).extrude(h)
    rear = rear.cut(hole(p.Z_CATCH - 1, p.CATCH_PLATE_T + 2)).translate((0, 0, -p.Z_CATCH))
    front = front.cut(hole(gap1 - 1, p.CATCH_PLATE_T + 2)).translate((0, 0, -gap1))
    L = gap1 - gap0 - 0.2
    hub = cq.Workplane("XY").circle(SLEEVE_OD["hub"] / 2).circle(p.CATCH_PIN_D / 2 + 0.15).extrude(L)
    spacer = cq.Workplane("XY").circle(SLEEVE_OD["spacer"] / 2).circle(1.65).extrude(L)
    return rear, front, hub, spacer


def printable_parts():
    import housing

    rear, front, hub, spacer = catch_plates()
    pw = pawl().translate((0, 0, -p.Z_CATCH))
    hk = hook().translate((0, 0, -z_hook()))
    return {
        "hook_stainless_5mm": hk,
        "catch_plate_rear": rear,
        "catch_plate_front": front,
        "catch_hub_sleeve": hub,
        "catch_spacer_sleeve": spacer,
        "pawl": pw,
        "pawl_front": pawl_front().translate((0, 0, -(p.Z_COVER - p.GAP - p.CATCH_PLATE_T))),
        "sear": sear().translate((0, 0, -z_sear())),
        # stroke clip laid flat
        "solenoid_stroke_clip": sol_spacer().translate((-p.SOL_AXIS[0], 0, -p.SOL_AXIS[1])).rotate((0, 0, 0), (1, 0, 0), 90),
        "housing_tub": housing.tub(),
        "housing_front_cover": housing.front_cover(),
        "housing_back_lid": housing.back_lid(),
        # antenna cap stood dome up for printing
        "housing_antenna_cap": housing.antenna_cap().translate((0, -housing.el.ANT_YZ[0], -housing.el.ANT_YZ[1]))
                                                    .rotate((0, 0, 0), (0, 1, 0), -90),
    }


def export():
    os.makedirs(OUT, exist_ok=True)
    asm = cq.Assembly(name="scotch_latch")
    for name, shape, rgb, a in build("latched", with_cover=True):
        asm.add(to_hang(shape), name=name, color=cq.Color(*rgb, a))   # as it hangs
    asm.save(os.path.join(OUT, "scotch_latch_latched.step"))
    for old in ("catch.stl", "base_plate.stl"):
        if os.path.exists(os.path.join(OUT, old)):
            os.remove(os.path.join(OUT, old))
    for n, s in printable_parts().items():
        bb = s.val().BoundingBox()
        print(f"{n:22s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f} mm  vol {s.val().Volume()/1000:5.2f} cm3")
        cq.exporters.export(s, os.path.join(OUT, f"{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    print("wrote", OUT)


if __name__ == "__main__":
    export()
    import render

    render.main()
