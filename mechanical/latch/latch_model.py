"""Parametric CadQuery model of the Scotch solenoid latch.

A rotary catch held by a spring pawl, tripped by a pull solenoid, modelled on a
cabinet-style electric lock. The "strike" is a small rigid stirrup: the catch
grabs its 5 mm steel bar, and a loop of TESA filament tape (20 mm wide) wraps
its 12 mm spool and the highline webbing.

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
        .fillet(4)
    )
    # entry channel for the catch bar, from the bottom edge up to the latched bar
    bx, by = p.bar_closed()
    w = p.BAR_D + 1.0
    chan = slot2d(cq.Workplane("XY"), (bx, y0 - 5), (bx, by), w).extrude(p.STACK_T + 1)
    plate = plate.cut(chan)
    # pivots and dogbone hole
    px, py = p.pawl_pivot()
    plate = plate.cut(
        cq.Workplane("XY").pushPoints([(0, 0), (px, py)]).circle(1.6).extrude(p.BASE_T)
    )
    plate = plate.cut(cq.Workplane("XY").center(14, 44).slot2D(14, 6).extrude(p.BASE_T))
    return plate


def cover_plate():
    c = base_plate().translate((0, 0, p.Z_COVER))
    return c


def catch():
    """Rotary catch in its latched pose."""
    bx, by = p.bar_closed()
    r_bar = math.hypot(bx, by)
    th_bar = math.atan2(by, bx)
    w = p.BAR_D + 0.6
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    body = wp.circle(p.CATCH_R).extrude(p.CATCH_T)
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
        .circle(3.0)
        .extrude(p.CATCH_T)
    )
    body = body.union(lobe)
    body = body.cut(wp.circle(2.0).extrude(p.CATCH_T))  # pivot hole
    return body


def pawl():
    """Pawl in its latched pose: a strut from its pivot to the notch, plus a
    tail out to the solenoid."""
    P = p.pawl_pivot()
    E = p.notch_point()
    dx, dy = p.notch_force_dir()
    T = p.pawl_tail()
    wp = cq.Workplane("XY").workplane(offset=p.Z_CATCH)
    arm = slot2d(wp, P, (E[0] + 2.5 * dx, E[1] + 2.5 * dy), p.PAWL_W).extrude(p.CATCH_T)
    tail = slot2d(wp, P, T, p.PAWL_W).extrude(p.CATCH_T)
    body = arm.union(tail)
    # square the tip so it sits flat on the radial notch face
    ang = math.degrees(math.atan2(dy, dx))
    tipblk = (
        wp.center(E[0] + 1.2 * dx, E[1] + 1.2 * dy)
        .transformed(rotate=(0, 0, ang))
        .rect(3.0, p.PAWL_W)
        .extrude(p.CATCH_T)
    )
    body = body.union(tipblk)
    body = body.cut(wp.pushPoints([P, T]).circle(1.6).extrude(p.CATCH_T))
    # cut the catch's rim out of the tip so the parts do not overlap
    body = body.cut(cq.Workplane("XY").circle(p.CATCH_R + 0.15).extrude(p.STACK_T))
    return body


def solenoid():
    """JF-0530B-class open-frame pull solenoid above the pawl tail."""
    T = p.pawl_tail()
    sx, sy, sz = p.SOL_BODY
    y_bot = T[1] + 7.0
    frame = (
        cq.Workplane("XY")
        .workplane(offset=p.BASE_T)
        .center(T[0], y_bot + sy / 2)
        .rect(sx, sy)
        .extrude(sz)
    )
    win = (
        cq.Workplane("XY")
        .workplane(offset=p.BASE_T + 1.2)
        .center(T[0], y_bot + sy / 2)
        .rect(sx + 2, sy - 2.4)
        .extrude(sz - 2.4)
    )
    frame = frame.cut(win)
    coil = (
        cq.Workplane("XZ", origin=(0, y_bot + 1.2, 0))
        .center(T[0], p.BASE_T + sz / 2)
        .circle(5.8)
        .extrude(-(sy - 2.4))
    )
    return frame, coil


def plunger(lift=0.0):
    T = p.pawl_tail()
    zc = p.Z_CATCH + p.CATCH_T / 2
    y0 = T[1] + lift - 1.0
    rod = (
        cq.Workplane("XZ", origin=(0, y0, 0))
        .center(T[0], zc)
        .circle(p.SOL_PLUNGER_D / 2)
        .extrude(-(16.0))
    )
    pin = cq.Workplane("XY").center(T[0], T[1] + lift).circle(1.5).extrude(p.STACK_T)
    return rod.union(pin)


def springs():
    """Torsion springs on the catch and pawl pivots, shown as coils of wire."""
    out = []
    P = p.pawl_pivot()
    for c, r in [((0, 0), 4.0), (P, 3.2)]:
        for k in range(3):
            out.append(
                cq.Solid.makeTorus(r, 0.45, pnt=cq.Vector(c[0], c[1], p.Z_COVER + p.COVER_T + 0.5 + 0.9 * k))
            )
    return out


def pivots():
    P = p.pawl_pivot()
    return (
        cq.Workplane("XY")
        .pushPoints([(0, 0), P])
        .circle(1.95)
        .extrude(p.STACK_T)
        .union(cq.Workplane("XY").pushPoints([(0, 0), P]).circle(3.0).extrude(-0.8))
    )


def microswitch():
    a = math.radians(150)
    lx, ly = (p.CATCH_R + 3.0) * math.cos(a), (p.CATCH_R + 3.0) * math.sin(a)
    body = (
        cq.Workplane("XY")
        .workplane(offset=p.BASE_T)
        .center(lx - 4.0, ly + 11.0)
        .rect(10.0, 19.8)
        .extrude(6.4)
    )
    lever = (
        cq.Workplane("XY")
        .workplane(offset=p.Z_CATCH + 1)
        .center(lx - 0.5, ly + 4)
        .rect(1.0, 10.0)
        .extrude(3.0)
    )
    return body, lever


def stirrup():
    """Rigid strike: 5 mm steel catch bar, two side links, 12 mm spool."""
    bx, by = p.bar_closed()
    sx, sy = bx, by - p.STIRRUP_PITCH
    z_in = p.Z_LINK_IN
    z_out = p.Z_LINK_IN + p.LINK_GAP
    bar = (
        cq.Workplane("XY")
        .workplane(offset=z_in - p.LINK_T)
        .center(bx, by)
        .circle(p.BAR_D / 2)
        .extrude(p.LINK_GAP + 2 * p.LINK_T)
    )
    spool = (
        cq.Workplane("XY")
        .workplane(offset=z_in)
        .center(sx, sy)
        .circle(p.SPOOL_D / 2)
        .extrude(p.LINK_GAP)
    )
    # flanges keep the tape centred on the spool
    for z in (z_in, z_out - 1.0):
        spool = spool.union(
            cq.Workplane("XY").workplane(offset=z).center(sx, sy).circle(p.SPOOL_D / 2 + 1.5).extrude(1.0)
        )
    links = None
    for z in (z_in - p.LINK_T, z_out):
        l = slot2d(cq.Workplane("XY").workplane(offset=z), (bx, by), (sx, sy), p.SPOOL_D + 1).extrude(p.LINK_T)
        links = l if links is None else links.union(l)
    metal = bar
    printed = spool.union(links)
    return metal, printed


def tape_and_webbing(drop=0.0, plies=4):
    """TESA loop wound round the spool and both webbings (main + backup)."""
    bx, by = p.bar_closed()
    sx, sy = bx, by - p.STIRRUP_PITCH - drop
    web_w, web_t, n_web = 25.0, 1.8, 2
    wy = sy - 55.0  # webbing pack centre
    pack_h = n_web * web_t + 0.4
    r = p.SPOOL_D / 2
    pts = [(sx + r * math.cos(2 * math.pi * i / 48), sy + r * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    pts += [(sx - web_w / 2, wy - pack_h / 2), (sx + web_w / 2, wy - pack_h / 2),
            (sx + web_w / 2, wy + pack_h / 2), (sx - web_w / 2, wy + pack_h / 2)]
    hull = convex_hull([(round(x, 4), round(y, 4)) for x, y in pts])
    z0 = p.Z_LINK_IN + (p.LINK_GAP - p.TAPE_W) / 2
    inner = cq.Workplane("XY").workplane(offset=z0).polyline(hull).close()
    t = plies * p.TAPE_T
    outer_solid = inner.offset2D(t, "arc").extrude(p.TAPE_W)
    inner_solid = cq.Workplane("XY").workplane(offset=z0 - 1).polyline(hull).close().extrude(p.TAPE_W + 2)
    loop = outer_solid.cut(inner_solid)
    webs = None
    for k in range(n_web):
        yk = wy - pack_h / 2 + 0.2 + web_t * (k + 0.5)
        w = (
            cq.Workplane("XY")
            .workplane(offset=z0 + p.TAPE_W / 2 - 60)
            .center(sx, yk)
            .rect(web_w, web_t - 0.1)
            .extrude(120)
            .edges("|Z")
            .fillet(0.8)
        )
        webs = w if webs is None else webs.union(w)
    return loop, webs


# --------------------------------------------------------------------------- assembly
def build(state="latched", with_cover=False, with_tape=True):
    """Return a list of (name, cq.Shape, rgb, alpha)."""
    released = state == "released"
    c_rot = p.catch_open_rot() if released else 0.0
    pw_rot = p.PAWL_RELEASE_ROT if released else 0.0
    lift = p.PAWL_TAIL * math.sin(math.radians(pw_rot))
    drop = 30.0 if released else 0.0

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
    bar, printed = stirrup()
    add("stirrup_bar", bar.translate((0, -drop, 0)), steel)
    add("stirrup_body", printed.translate((0, -drop, 0)), (0.9, 0.9, 0.86))
    if with_tape:
        loop, webs = tape_and_webbing(drop)
        add("tesa_loop", loop, (0.95, 0.8, 0.25), 0.95)
        add("webbing", webs, (0.85, 0.15, 0.2))
    if with_cover:
        add("cover_plate", cover_plate(), (0.6, 0.75, 0.9), 0.25)
    return parts


def export():
    os.makedirs(OUT, exist_ok=True)
    asm = cq.Assembly(name="scotch_latch")
    for name, shape, rgb, a in build("latched", with_cover=True):
        asm.add(shape, name=name, color=cq.Color(*rgb, a))
    asm.save(os.path.join(OUT, "scotch_latch_latched.step"))
    printable = {
        "catch": catch(),
        "pawl": pawl(),
        "base_plate": base_plate(),
        "stirrup_body": stirrup()[1],
    }
    for n, s in printable.items():
        cq.exporters.export(s, os.path.join(OUT, f"{n}.stl"))
    print("wrote", OUT)


if __name__ == "__main__":
    export()
    import render

    render.main()
