"""Parametric CadQuery model of the Scotch solenoid latch.

A rotary catch held by a spring pawl, tripped by a solenoid, modelled on a
cabinet-style electric lock. The strike is tape only: a loop of TESA filament
tape (20 mm wide) wound round the highline webbing and round a 7 mm toggle of
rolled TESA. The catch is two 3 mm plates (the cabinet-lock profile, doubled)
spanning the tape width, so the toggle is held at both ends. Only tape is left on the highline after release.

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
    plate = plate.cut(
        cq.Workplane("XY").pushPoints([(0, 0), (px, py)]).circle(1.6).extrude(p.BASE_T)
    )
    plate = plate.cut(cq.Workplane("XY").center(-6.5, 18.5).slot2D(9, 4.5).extrude(p.BASE_T))  # dogbone
    return plate.cut(throat(p.BASE_T - p.THROAT_D))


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
    plate = plate.cut(cq.Workplane("XY").pushPoints([(0, 0), (px, py)]).circle(1.6).extrude(p.STACK_T + 1))
    plate = plate.cut(cq.Workplane("XY").workplane(offset=p.Z_COVER).circle(p.CSPRING_POCKET_R).extrude(p.CSPRING_POCKET_D))
    return plate.cut(throat(p.Z_COVER))


def bottom_wall():
    """Wall along the bottom of the box with a mouth for the toggle."""
    x0, x1 = p.PLATE_X
    y0 = p.PLATE_Y[0]
    bx, _ = p.bar_closed()
    w = 27.0  # housing.MOUTH_W: room for the loop legs
    wp = cq.Workplane("XY").workplane(offset=p.BASE_T)
    h = 1.6
    left = wp.center((x0 + 1 + bx - w / 2) / 2, y0 + h / 2).rect(bx - w / 2 - x0 - 1, h).extrude(p.Z_COVER - p.BASE_T)
    right = wp.center((bx + w / 2 + x1 - 1) / 2, y0 + h / 2).rect(x1 - 1 - bx - w / 2, h).extrude(p.Z_COVER - p.BASE_T)
    return left.union(right)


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
    # locking notch: rim cut back by NOTCH_DEPTH from NOTCH_ANGLE to +45 deg,
    # leaving a radial face at NOTCH_ANGLE for the pawl tip to bear on
    a0 = math.radians(p.NOTCH_ANGLE)
    a1 = math.radians(p.NOTCH_ANGLE + 45)
    R = p.CATCH_R + 1
    pts = [(0, 0)] + [
        (R * math.cos(a0 + (a1 - a0) * i / 12), R * math.sin(a0 + (a1 - a0) * i / 12))
        for i in range(13)
    ]
    wedge = wp.polyline(pts).close().extrude(p.CATCH_T)
    keep = wp.circle(p.CATCH_R - p.NOTCH_DEPTH).extrude(p.CATCH_T)
    body = body.cut(wedge.cut(keep))
    # lobe that presses the latch microswitch when latched
    lobe_a = math.radians(150)
    lobe = (
        wp.center(p.CATCH_R * math.cos(lobe_a), p.CATCH_R * math.sin(lobe_a))
        .circle(2.5)
        .extrude(p.CATCH_PLATE_T)
    )
    body = body.union(lobe)
    body = body.cut(wp.circle(1.6).extrude(p.CATCH_T))  # 3 mm pivot shaft
    body = body.cut(wp.center(*p.CSPRING_LEG_PLATE).circle(0.45).extrude(p.CATCH_T))  # catch spring leg
    # twin plates (like the cabinet lock's catch, doubled) joined by a hub tube
    # round the pin and one spacer pin: the toggle spans the gap between plates
    gap0, gap1 = p.Z_CATCH + p.CATCH_PLATE_T, p.Z_COVER - p.GAP - p.CATCH_PLATE_T
    body = body.cut(cq.Workplane("XY").workplane(offset=gap0).circle(p.CATCH_R + 6).extrude(gap1 - gap0))
    wg = cq.Workplane("XY").workplane(offset=gap0)
    body = body.union(wg.circle(2.7).circle(1.6).extrude(gap1 - gap0))
    body = body.union(wg.center(0, 9.0).circle(1.5).extrude(gap1 - gap0))
    return body


def pawl():
    """Pawl in its latched pose: a strut from its pivot to the notch, plus a
    tail out to the solenoid."""
    P = p.pawl_pivot()
    E = p.notch_point()
    dx, dy = p.notch_force_dir()
    T = p.pawl_tail()
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    arm = slot2d(wp, P, (E[0] + 2.5 * dx, E[1] + 2.5 * dy), p.PAWL_W).extrude(p.PAWL_T)
    tail = slot2d(wp, P, T, p.PAWL_W).extrude(p.PAWL_T)
    body = arm.union(tail)
    # square the tip so it sits flat on the radial notch face
    ang = math.degrees(math.atan2(dy, dx))
    tipblk = (
        wp.center(E[0] + 1.2 * dx, E[1] + 1.2 * dy)
        .transformed(rotate=(0, 0, ang))
        .rect(3.0, p.PAWL_W)
        .extrude(p.PAWL_T)
    )
    body = body.union(tipblk)
    body = body.cut(wp.pushPoints([P, T]).circle(1.6).extrude(p.PAWL_T))
    # cut the catch's rim out of the tip so the parts do not overlap
    body = body.cut(cq.Workplane("XY").circle(p.CATCH_R + 0.15).extrude(p.STACK_T))
    return body


def solenoid():
    """JF-0530B-class open-frame solenoid, standing beside the catch and
    pushing the pawl tail up from below."""
    T = p.pawl_tail()
    sx, sy, sz = p.SOL_BODY
    y_top = T[1] - p.SOL_GAP
    yc = y_top - sy / 2
    frame = (
        cq.Workplane("XY").workplane(offset=p.BASE_T)
        .center(T[0], yc).rect(sx, sy).extrude(sz)
    )
    win = (
        cq.Workplane("XY").workplane(offset=p.BASE_T + 1.2)
        .center(T[0], yc).rect(sx + 2, sy - 2.4).extrude(sz - 2.4)
    )
    frame = frame.cut(win)
    coil = (
        cq.Workplane("XZ", origin=(0, y_top - 1.2, 0))
        .center(T[0], p.BASE_T + sz / 2)
        .circle(min(sx, sz) / 2 - 0.6)
        .extrude(sy - 2.4)
    )
    return frame, coil


def plunger(lift=0.0):
    T = p.pawl_tail()
    zc = p.BASE_T + p.SOL_BODY[2] / 2
    y_top = T[1] + lift - p.PAWL_W / 2 - 2.0
    rod = (
        cq.Workplane("XZ", origin=(0, y_top, 0))
        .center(T[0], zc)
        .circle(p.SOL_PLUNGER_D / 2)
        .extrude(p.SOL_GAP + 8.0 - 1.5)
    )
    # round nose (a 3 mm cross pin) so the pawl tail can roll across it as it swings
    pad = cq.Workplane("XY").workplane(offset=p.Z_CATCH - 0.5).center(T[0], T[1] + lift - p.PAWL_W / 2 - 1.6).circle(1.5).extrude(p.PAWL_T + 1.0)
    return rod.union(pad)


def springs():
    """Torsion springs on the catch and pawl pivots, shown as coils of wire."""
    out = []
    P = p.pawl_pivot()
    for k in range(3):  # pawl spring, above the pawl
        out.append(cq.Solid.makeTorus(3.0, 0.45, pnt=cq.Vector(P[0], P[1], p.Z_CATCH + p.PAWL_T + 0.6 + 0.9 * k)))
    w = p.CSPRING_WIRE
    for k in range(p.CSPRING_TURNS):  # catch spring, in the pocket in the front cover
        out.append(cq.Solid.makeTorus(p.CSPRING_R, w / 2, pnt=cq.Vector(0, 0, p.Z_COVER + w / 2 + 0.05 + w * k)))
    return out


def pivots():
    P = p.pawl_pivot()
    return (
        cq.Workplane("XY")
        .pushPoints([(0, 0), P])
        .circle(1.5)
        .extrude(p.STACK_T)
        .union(cq.Workplane("XY").pushPoints([(0, 0), P]).circle(3.0).extrude(-0.8))
    )


def microswitch():
    """Subminiature switch (about 13 x 6 x 6.5 mm) left of the catch, pressed
    by the catch lobe when latched."""
    a = math.radians(150)
    lx, ly = (p.CATCH_R + 3.0) * math.cos(a), (p.CATCH_R + 3.0) * math.sin(a)
    body = (
        cq.Workplane("XY").workplane(offset=p.BASE_T)
        .center(lx - 2.0, ly + 8.5).rect(5.8, 12.8).extrude(6.5)
    )
    lever = (
        cq.Workplane("XY").workplane(offset=p.Z_CATCH + 1)
        .center(lx + 0.3, ly + 3.0).rect(0.8, 6.0).extrude(3.0)
    )
    return body, lever


def toggle_tape_and_webbing(drop=0.0):
    """Rolled-TESA toggle, the TESA loop wound round it and both webbings
    (main + backup), and the webbing."""
    bx, by = p.bar_closed()
    tx, ty = bx, by - drop
    web_w, web_t, n_web = 25.0, 1.8, 2
    wy = ty - p.LOOP_DROP
    pack_h = n_web * web_t + 0.4
    z0 = p.Z_CATCH + (p.CATCH_T - p.TAPE_W) / 2
    r = p.TOGGLE_D / 2
    zt = p.Z_CATCH + (p.CATCH_T - p.TOGGLE_L) / 2
    toggle = cq.Workplane("XY").workplane(offset=zt).center(tx, ty).circle(r).circle(0.6).extrude(p.TOGGLE_L)
    pts = [(tx + r * math.cos(2 * math.pi * i / 48), ty + r * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    pts += [(tx - web_w / 2, wy - pack_h / 2), (tx + web_w / 2, wy - pack_h / 2),
            (tx + web_w / 2, wy + pack_h / 2), (tx - web_w / 2, wy + pack_h / 2)]
    hull = convex_hull([(round(x, 4), round(y, 4)) for x, y in pts])
    t = p.LOOP_TURNS * p.TAPE_T
    outer = cq.Workplane("XY").workplane(offset=z0).polyline(hull).close().offset2D(t, "arc").extrude(p.TAPE_W)
    inner = cq.Workplane("XY").workplane(offset=z0 - 1).polyline(hull).close().extrude(p.TAPE_W + 2)
    loop = outer.cut(inner)
    webs = None
    for k in range(n_web):
        yk = wy - pack_h / 2 + 0.2 + web_t * (k + 0.5)
        w = (
            cq.Workplane("XY")
            .workplane(offset=z0 + p.TAPE_W / 2 - 50)
            .center(tx, yk)
            .rect(web_w, web_t - 0.1)
            .extrude(100)
            .edges("|Z")
            .fillet(0.8)
        )
        webs = w if webs is None else webs.union(w)
    return toggle, loop, webs


# --------------------------------------------------------------------------- assembly
def build(state="latched", with_cover=False, with_tape=True):
    """Return a list of (name, cq.Shape, rgb, alpha)."""
    released = state == "released"
    c_rot = p.catch_open_rot() if released else 0.0
    pw_rot = p.PAWL_RELEASE_ROT if released else 0.0
    lift = p.PAWL_TAIL * math.sin(math.radians(pw_rot))
    drop = 16.0 if released else 0.0

    parts = []
    add = lambda n, s, c, a=1.0: parts.append((n, s.val() if hasattr(s, "val") else s, c, a))
    steel = (0.62, 0.64, 0.68)
    add("base_plate", base_plate(), (0.16, 0.17, 0.2))
    add("catch", rot_z(catch(), c_rot), (0.85, 0.42, 0.12))
    add("pawl", rot_z(pawl(), pw_rot, p.pawl_pivot()), (0.18, 0.45, 0.8))
    add("pivots", pivots(), steel)
    for i, s in enumerate(springs()):
        add(f"spring{i}", s, (0.8, 0.8, 0.82))
    frame, coil = solenoid()
    add("solenoid_frame", frame, steel)
    add("solenoid_coil", coil, (0.15, 0.3, 0.85))
    add("plunger", plunger(lift), (0.75, 0.76, 0.78))
    sw, lever = microswitch()
    add("microswitch", sw, (0.1, 0.1, 0.1))
    add("switch_lever", lever, steel)
    add("bottom_wall", bottom_wall(), (0.16, 0.17, 0.2))
    if with_tape:
        toggle, loop, webs = toggle_tape_and_webbing(drop)
        add("tesa_toggle", toggle, (0.93, 0.88, 0.62))
        add("tesa_loop", loop, (0.95, 0.75, 0.2))
        add("webbing", webs, (0.85, 0.15, 0.2))
    if with_cover:
        add("cover_plate", cover_plate(), (0.6, 0.75, 0.9), 0.25)
    return parts


SLEEVE_OD = {"hub": 5.4, "spacer": 4.5}
SPACER_XY = (0.0, 9.0)


def catch_plates():
    """The catch as printed: two flat 3 mm plates. The hub tube and spacer pin
    of the assembly model become two short printed sleeves on steel 3 mm
    dowels (pivot shaft and spacer dowel), which also key the plates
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
    hub = cq.Workplane("XY").circle(SLEEVE_OD["hub"] / 2).circle(1.65).extrude(L)
    spacer = cq.Workplane("XY").circle(SLEEVE_OD["spacer"] / 2).circle(1.65).extrude(L)
    return rear, front, hub, spacer


def printable_parts():
    import housing

    rear, front, hub, spacer = catch_plates()
    pw = pawl().translate((0, 0, -p.Z_CATCH))
    return {
        "catch_plate_rear": rear,
        "catch_plate_front": front,
        "catch_hub_sleeve": hub,
        "catch_spacer_sleeve": spacer,
        "pawl": pw,
        "housing_tub": housing.tub(),
        "housing_front_cover": housing.front_cover(),
        "housing_back_lid": housing.back_lid(),
    }


def export():
    os.makedirs(OUT, exist_ok=True)
    asm = cq.Assembly(name="scotch_latch")
    for name, shape, rgb, a in build("latched", with_cover=True):
        asm.add(shape, name=name, color=cq.Color(*rgb, a))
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
