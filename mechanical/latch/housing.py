"""Printable ASA housing for the Scotch.

Three printed parts, held with M3 screws into brass heat-set inserts:

- tub: perimeter walls, the bulkhead that the latch is built on (the latch
  "base plate"), the floor with the mouth for the tape loop, the dogbone lug,
  and the antenna pocket. Print it standing on its back opening, so every
  layer is an XY plane and the hanging load (along Y) runs along the layers.
- front cover: closes the latch bay and carries the front ends of the steel
  catch and pawl pins. 4 x M3 x 10 countersunk screws into inserts in the tub.
- back lid: closes the dry electronics bay. 4 x M3 x 8 screws into inserts,
  with a 1.5 mm cord gasket (or a printed TPU gasket) in a groove.

The latch bay is wet by design: the tape loop mouth is open at the bottom, so
water drains out the same way. The electronics bay behind the bulkhead is the
dry side. The antenna sits in a pocket open to the dry side only. Solenoid and
latch-switch wires pass through one 3 mm hole in the bulkhead, sealed with
silicone or hot glue.
"""

import cadquery as cq

import electronics as el
import params as p

W = el.WALL
INSERT_HOLE = 4.0   # M3 heat-set insert, 4.6 mm OD knurl, 5.7 mm long: 4.0 mm hole, 6.5 mm deep
BOSS_D = 7.5
SCREW_CLEAR = 3.4

X0, X1, Y0, Y1, Z0 = el.X0, el.X1, el.Y0, el.Y1, el.Z0
HOOK_PIN_Z0 = 0.5                  # bottom of the hook pin's blind hole (bulkhead is 0..BASE_T)


def lm_z_hook():
    import latch_model
    return latch_model.z_hook()


ZF = p.Z_COVER                     # front face of the tub, where the cover sits

# front cover screws, placed clear of the antenna, mouth, solenoid and latch switch.
# The right one moved down from the top corner (2026-12-21) to make room for the sear's swing
FRONT_SCREWS = [(X1 - 2.5, 1.0), (12.0, Y0 + 2.5), (X0 + 2.5, Y1 - 2.5), (X0 + 2.5, 8.0)]  # left one sits above the hook pivot, clear of the hook's swing
SEAR_STOP_BOX = (32.8, X1, 10.0, 13.0)   # x0, x1, y0, y1 of the sear stop block on the right wall
SEAR_STOP_Z1 = 14.0                      # the sear's ear stops under it, the sear spring's leg rests on top
SOL_WIRE_XY = (31.0, -10.0)              # solenoid and switch wires through the bulkhead
BACK_SCREWS = [(X0 + 2.5, Y0 + 2.5), (X1 - 2.5, Y0 + 2.5), (X0 + 2.5, Y1 - 2.5), (X1 - 2.5, Y1 - 2.5)]


def box(x0, x1, y0, y1, z0, z1):
    return el.box(x0, x1, y0, y1, z0, z1)


def bosses(points, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(points).circle(BOSS_D / 2).extrude(z1 - z0)


def insert_holes(points, z_face, depth, direction=-1):
    """Blind holes for heat-set inserts, drilled from z_face into the part."""
    if direction < 0:
        return cq.Workplane("XY").workplane(offset=z_face - depth).pushPoints(points).circle(INSERT_HOLE / 2).extrude(depth)
    return cq.Workplane("XY").workplane(offset=z_face).pushPoints(points).circle(INSERT_HOLE / 2).extrude(depth)


def tub():
    outer = box(X0 - W, X1 + W, Y0 - W, Y1 + W, Z0, ZF).edges("|Z").fillet(3)
    t = outer.cut(box(X0, X1, Y0, Y1, Z0 - 1, ZF + 1))
    # bulkhead = the latch base plate, across the whole inside
    t = t.union(box(X0, X1, Y0, Y1, 0.0, p.BASE_T))
    # screw bosses with inserts: front (latch bay) and back (electronics bay)
    t = t.union(bosses(FRONT_SCREWS, p.BASE_T, ZF)).cut(insert_holes(FRONT_SCREWS, ZF, 6.5))
    t = t.union(bosses(BACK_SCREWS, Z0, Z0 + 8.0)).cut(insert_holes(BACK_SCREWS, Z0, 6.5, +1))
    # pin holes in the bulkhead: 3 mm hardened dowels, catch and pawl
    P = p.pawl_pivot()
    # blind (0.5 mm skin left) so the dry bay stays sealed; press fit
    t = t.cut(cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).pushPoints([(0, 0), P]).circle(1.5).extrude(p.BASE_T - HOOK_PIN_Z0))
    # hook pivot: 4 mm stainless pin in a blind hole so the dry bay stays
    # sealed. The boss stands on the FRONT of the bulkhead, up to 0.5 mm behind
    # the hook plate (a rear boss hit the board in the dry bay).
    zb = lm_z_hook() - 0.5
    t = t.union(cq.Workplane("XY").workplane(offset=p.BASE_T).center(*p.HOOK_PIVOT).circle(4.5).extrude(zb - p.BASE_T))
    t = t.cut(cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).center(*p.HOOK_PIVOT).circle(2.0).extrude(zb - HOOK_PIN_Z0 + 0.1))
    # post for the pawl spring's fixed leg
    import latch_model as lm
    t = t.union(cq.Workplane("XY").workplane(offset=p.BASE_T).center(*lm.pspring_post_xy()).circle(p.PSPRING_POST_R)
                .extrude(p.Z_CATCH + p.PAWL_T + 0.3 + p.PSPRING_WIRE * p.PSPRING_TURNS + 1.0 - p.BASE_T))
    # sear pin: blind hole in a boss that also sets the sear's height
    S = p.SEAR_S
    t = t.union(cq.Workplane("XY").workplane(offset=p.BASE_T).center(*S).circle(3.0).extrude(lm.z_sear() - 0.2 - p.BASE_T))
    t = t.cut(cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).center(*S).circle(1.5).extrude(lm.z_sear() - 0.2 - HOOK_PIN_Z0))
    # sear stop block on the right wall
    x0, x1, y0, y1 = SEAR_STOP_BOX
    t = t.union(box(x0, x1 + 0.1, y0, y1, p.BASE_T - 0.1, SEAR_STOP_Z1).edges("|Z and <X").fillet(0.8))
    # solenoid and latch switch mounting: M2/M3 inserts from the front face of the bulkhead
    sol_pts = [(p.SOL_X - 4.5, p.SOL_TOP_Y - 3.0), (p.SOL_X + 4.5, p.SOL_TOP_Y - 3.0)]
    t = t.cut(insert_holes(sol_pts, p.BASE_T, 3.5))
    # wire pass-through for solenoid and switch (seal with silicone)
    t = t.cut(cq.Workplane("XY").center(*SOL_WIRE_XY).circle(1.5).extrude(p.BASE_T))
    # USB-C charging port through the left wall, lined up with the Heltec's connector,
    # with a recess for a silicone dust plug (or a printed TPU plug)
    t = t.cut(usb_port())
    # slot in the floor (and the bottom of the left wall) that the hook's lower
    # arm swings in, and the fixed keeper below the floor that closes the jaw
    import latch_model as lm
    zh = lm.z_hook()
    t = t.cut(box(X0 - W - 1, lm.HOOK_SLOT_X[1], Y0 - W - 1, Y0 + 0.1, zh - 0.6, zh + p.HOOK_T + 0.6))
    t = t.cut(box(X0 - W - 1, X0 + 0.1, Y0 - W - 1, Y0 + 4.0, zh - 0.6, zh + p.HOOK_T + 0.6))
    t = t.union(lm.keeper(Y0))
    # small drain in the floor of the latch bay at the solenoid side
    t = t.cut(cq.Workplane("XZ", origin=(0, Y0 + 0.1, 0)).center(32.5, (p.BASE_T + ZF) / 2).circle(1.5).extrude(W + 0.2))
    # dogbone lug on top: a rib the full depth of the tub, with concave root
    # fillets (no undercut at the junction), centred over the jaw
    t = t.union(lug())
    return t


LUG_NECK = 14.0
LUG_ROOT_R = 6.0
LUG_HOLE_D = 6.0
LUG_X = p.JAW_C[0]   # over the jaw, so the box hangs plumb under line load


def lug():
    """Profile in XY, extruded along Z over the tub depth. Cord or dogbone
    passes front to back through the hole. Ligament above the hole: 4 mm."""
    y0 = Y1 + W
    zc0, zc1 = Z0 + 2.0, ZF - 2.0
    hc = y0 + 8.0
    wp = cq.Workplane("XY").workplane(offset=zc0)
    body = wp.center(0, (y0 - 1 + hc) / 2).rect(LUG_NECK, hc - y0 + 1).extrude(zc1 - zc0)
    body = body.union(wp.center(0, hc).circle(LUG_NECK / 2).extrude(zc1 - zc0))
    for sgn in (-1, 1):
        x_in, x_out = sgn * LUG_NECK / 2, sgn * (LUG_NECK / 2 + LUG_ROOT_R)
        blk = box(min(x_in, x_out), max(x_in, x_out), y0 - 1, y0 + LUG_ROOT_R, zc0, zc1)
        cut = cq.Workplane("XY").workplane(offset=zc0 - 1).center(x_out, y0 + LUG_ROOT_R).circle(LUG_ROOT_R).extrude(zc1 - zc0 + 2)
        body = body.union(blk.cut(cut))
    body = body.cut(cq.Workplane("XY").workplane(offset=zc0 - 1).center(0, hc).circle(LUG_HOLE_D / 2).extrude(zc1 - zc0 + 2))
    return body.translate((LUG_X, 0, 0))


def usb_centre():
    bx, by, bz = el.BOARD
    w, hgt, th = el.BOARD_DIM
    return (by + 12.75, bz + th - 3.45)  # y, z of the USB-C receptacle centre


def usb_port():
    yc, zc = usb_centre()
    hole = box(X0 - W - 0.1, X0 + 0.1, yc - 4.9, yc + 4.9, zc - 2.0, zc + 2.0)
    recess = box(X0 - W - 0.1, X0 - W + 1.2, yc - 6.5, yc + 6.5, zc - 3.5, zc + 3.5)
    return hole.union(recess)


def front_cover():
    c = box(X0 - W, X1 + W, Y0 - W, Y1 + W, ZF, ZF + p.COVER_T).edges("|Z").fillet(3)
    # countersunk clearance holes
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).pushPoints(FRONT_SCREWS).circle(SCREW_CLEAR / 2).extrude(p.COVER_T))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T - 1.7).pushPoints(FRONT_SCREWS).circle(3.0).extrude(1.8))
    # blind holes for the front ends of the pins (3 mm deep)
    P = p.pawl_pivot()
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).center(*P).circle(1.6).extrude(p.COVER_T))  # pawl pin runs through: it carries the manual lever
    c = c.cut(manual_pocket())
    # sear pin: a pillar down to just in front of the sear spring, blind hole up into the cover
    import latch_model as lm
    S = p.SEAR_S
    zp = lm.z_sear() + p.SEAR_T + 0.3 + p.SSPRING_WIRE * p.SSPRING_TURNS + 0.2
    c = c.union(cq.Workplane("XY").workplane(offset=zp).center(*S).circle(2.8).extrude(ZF - zp + 0.5))
    c = c.cut(cq.Workplane("XY").workplane(offset=zp).center(*S).circle(1.5).extrude(ZF + 3.0 - zp))
    # catch return spring: pocket round the catch pin, clear of the throat, with
    # a hole for the spring's fixed leg. A 2 mm boss on the outside gives the
    # catch pin back the depth the pocket takes: 5 mm blind hole
    c = c.union(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T).circle(4.5).extrude(2.0))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).circle(p.CSPRING_POCKET_R).extrude(p.CSPRING_POCKET_D))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).circle(1.5).extrude(5.0))
    c = c.cut(catch_spring_slot())
    # hook pivot pin, 4 mm, front end: blind hole on a 2 mm boss
    c = c.union(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T).center(*p.HOOK_PIVOT).circle(4.5).extrude(2.0))
    return c.cut(cq.Workplane("XY").workplane(offset=ZF).center(*p.HOOK_PIVOT).circle(2.0).extrude(5.0))


def catch_spring_slot():
    """Arc slot right through the cover (and its boss) for the catch spring's
    fixed leg, CSPRING_WIND long, ending in a small bay that opens outward:
    the wound leg springs into the bay and its wall stops it unwinding."""
    import math
    cx, cy = p.CSPRING_LEG_COVER
    r = math.hypot(cx, cy)
    a1 = math.degrees(math.atan2(cy, cx))
    w = p.CSPRING_WIRE / 2 + 0.2
    out = None
    for k in range(13):
        a = math.radians(a1 - p.CSPRING_WIND + k * p.CSPRING_WIND / 12)
        d = cq.Workplane("XY").workplane(offset=ZF - 0.1).center(r * math.cos(a), r * math.sin(a)).circle(w).extrude(p.COVER_T + 2.3)
        out = d if out is None else out.union(d)
    a = math.radians(a1)
    bay = cq.Workplane("XY").workplane(offset=ZF - 0.1).center((r + 0.6) * math.cos(a), (r + 0.6) * math.sin(a)).circle(w).extrude(p.COVER_T + 2.3)
    return out.union(bay)


def manual_pocket():
    """Pocket for the manual release lever (flush, so webbing can't snag it),
    swept over its travel, with a finger scoop under the tab, plus the arc
    slot for the trip pin right through the cover."""
    import math
    import latch_model as lm
    P = p.pawl_pivot()
    tp = lm.trip_pin_xy()
    z0 = ZF + p.COVER_T - p.MAN_POCKET_D
    wp = lambda: cq.Workplane("XY").workplane(offset=z0)
    h = p.MAN_POCKET_D + 0.1
    sweep = None
    for a in [k * p.MAN_TRAVEL / 4 for k in range(5)]:
        o = lm.slot2d(wp(), (P[0] - p.MAN_L, P[1]), P, p.MAN_W + 0.8).extrude(h)
        o = o.union(lm.slot2d(wp(), P, tp, 5.2 + 0.8).extrude(h))
        o = o.union(wp().center(*P).circle(4.4).extrude(h)).union(wp().center(P[0] - p.MAN_L, P[1]).circle(4.9).extrude(h))
        o = o.rotate((P[0], P[1], 0), (P[0], P[1], 1), a)
        sweep = o if sweep is None else sweep.union(o)
    # finger scoop below the tab
    tr = math.radians(p.MAN_TRAVEL)
    tip_low = (P[0] - p.MAN_L * math.cos(tr), P[1] - p.MAN_L * math.sin(tr))
    scoop = wp().center(tip_low[0], tip_low[1] - 2.8).ellipse(5.5, 2.5).extrude(h)
    sweep = sweep.union(scoop)
    # arc slot for the trip pin
    r = math.hypot(tp[0] - P[0], tp[1] - P[1])
    a0 = math.atan2(tp[1] - P[1], tp[0] - P[0])
    slot = None
    for k in range(7):
        a = a0 + math.radians(-2.0 + k * (p.MAN_TRAVEL + 4.0) / 6)
        d = cq.Workplane("XY").workplane(offset=ZF - 0.1).center(P[0] + r * math.cos(a), P[1] + r * math.sin(a)).circle(1.8).extrude(p.COVER_T + 0.2)
        slot = d if slot is None else slot.union(d)
    # push-fit magnet under the lever: holds the (magnetic, 420 stainless) lever
    # flush, so a brush from the webbing can't flick it when the line is slack
    mag = cq.Workplane("XY").workplane(offset=z0 - p.MAN_MAG_T).center(*manual_magnet_xy()).circle(p.MAN_MAG_D / 2 + 0.05).extrude(p.MAN_MAG_T + 0.1)
    return sweep.union(slot).union(mag)


def manual_magnet_xy():
    P = p.pawl_pivot()
    return (P[0] - p.MAN_L + 9.0, P[1])


def throat_slot(z0):
    """Vertical slot from below the floor up to the latched toggle position,
    THROAT_D deep. With the matching slot in the other part it is the latch's
    fishmouth: the toggle can only move up and down in it."""
    bx, by = p.bar_closed()
    r = (p.TOGGLE_D + 0.5) / 2
    wp = cq.Workplane("XY").workplane(offset=z0)
    rect = wp.center(bx, (Y0 - W - 1 + by) / 2).rect(2 * r, by - (Y0 - W - 1)).extrude(p.THROAT_D)
    return rect.union(wp.center(bx, by).circle(r).extrude(p.THROAT_D))


def back_lid():
    lid = box(X0 - W, X1 + W, Y0 - W, Y1 + W, Z0 - W, Z0).edges("|Z").fillet(3)
    lid = lid.cut(cq.Workplane("XY").workplane(offset=Z0 - W).pushPoints(BACK_SCREWS).circle(SCREW_CLEAR / 2).extrude(W))
    # gasket groove on the inner face, on the wall centreline
    g = W / 2
    ring = box(X0 - g - 0.75, X1 + g + 0.75, Y0 - g - 0.75, Y1 + g + 0.75, Z0 - 0.9, Z0).cut(
        box(X0 - g + 0.75, X1 + g - 0.75, Y0 - g + 0.75, Y1 + g - 0.75, Z0 - 1.0, Z0 + 0.1)
    )
    return lid.cut(ring)


def pins():
    """3 mm hardened steel dowels: catch and pawl pivots, bulkhead to cover."""
    P = p.pawl_pivot()
    catch_pin = cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).circle(1.5).extrude(ZF + 5.0 - HOOK_PIN_Z0)
    hook_pin = cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0 + 0.1).center(*p.HOOK_PIVOT).circle(2.0).extrude(ZF + 4.9 - (HOOK_PIN_Z0 + 0.1))
    # pawl pin runs right through the cover and the manual lever; e-clip outside
    pawl_pin = cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).center(*P).circle(1.5).extrude(ZF + p.COVER_T + 1.0 - HOOK_PIN_Z0)
    # sear pin: bulkhead to the cover's pillar, blind both ends
    sear_pin = cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0 + 0.1).center(*p.SEAR_S).circle(1.5).extrude(ZF + 2.9 - HOOK_PIN_Z0 - 0.1)
    return catch_pin.union(pawl_pin).union(hook_pin).union(sear_pin)


def inserts():
    pts_f = [(x, y, ZF - 5.7) for x, y in FRONT_SCREWS]
    pts_b = [(x, y, Z0) for x, y in BACK_SCREWS]
    out = None
    for x, y, z in pts_f + pts_b:
        s = cq.Workplane("XY").workplane(offset=z).center(x, y).circle(2.3).circle(1.25).extrude(5.7)
        out = s if out is None else out.union(s)
    return out


def outer_size():
    return (X1 - X0 + 2 * W, Y1 - Y0 + 2 * W, ZF + p.COVER_T - (Z0 - W))


if __name__ == "__main__":
    import os

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    for name, fn in [("housing_tub", tub), ("housing_front_cover", front_cover), ("housing_back_lid", back_lid)]:
        cq.exporters.export(fn(), os.path.join(out, f"{name}.stl"))
    print("outer", [round(v, 1) for v in outer_size()])
