"""Printable PETG housing for the Scotch.

Three printed parts, held with M3 screws into brass heat-set inserts:

- tub: perimeter walls, the bulkhead that the latch is built on (the latch
  "base plate"), the floor with the slot the hook swings in, the dogbone tab,
  the shelf for the antenna's SMA bulkhead and the chimney its top stands in.
  Print it standing on its back
  opening, so every layer is an XY plane and the hanging load runs along the
  layers.
- front cover: closes the latch bay, carries the front ends of the steel
  pins and clamps the solenoid. 5 x M3 x 10 countersunk screws into inserts.
- back lid: closes the electronics bay. 6 x M3 x 8 screws into inserts. No
  gasket: the box doesn't need to be waterproof (Cal, 2026-12-23).
- antenna cap: the dome that closes the antenna's chimney, held by a dab of
  silicone or glue.

Since 2026-12-22 (Cal: "redesign so it hangs symmetrical from the curtain
line") the latch stands on its end in the box: the box is modelled in core
coordinates (see params.py) and hangs with core -X down. The tab, the hook's
floor slot and the keeper are drawn upright in hang
coordinates and turned into core coordinates. The tab is straight above the
jaw and the box is symmetric about that line.

The latch bay is open at the bottom (the hook's slot in the floor). The
electronics sit behind the bulkhead. Nothing is sealed: Cal (2026-12-23) said
waterproofing isn't needed, so the back lid's gasket, the USB plug recess and
the sealant are gone. The antenna is inside (Cal, 2026-12-22: nothing outside
that can snag): a 54.5 mm stub standing on an SMA bulkhead in a shelf beside
the board, its top 15 mm in a chimney on the top face closed by a domed cap.
Solenoid and latch-switch wires pass through one 5 mm hole in the bulkhead.
The custom receiver board screws to two M2 standoffs and a peg behind the
bulkhead; the battery clips into a cradle on the back lid, which also carries
the two LED light pipes (2026-12-23).
"""

import math

import cadquery as cq

import electronics as el
import params as p

W = el.WALL
INSERT_HOLE = 4.0   # M3 heat-set insert, 4.6 mm OD knurl, 5.7 mm long: 4.0 mm hole, 6.5 mm deep
BOSS_D = 7.5
SCREW_CLEAR = 3.4

X0, X1, Y0, Y1, Z0 = el.X0, el.X1, el.Y0, el.Y1, el.Z0
HOOK_PIN_Z0 = 0.5                  # bottom of the hook pin's blind hole (bulkhead is 0..BASE_T)
CATCH_PIN_Z0 = -p.CATCH_REAR_BOSS + 0.5   # bottom of the catch pin's blind hole, in the rear boss


def lm_z_hook():
    import latch_model
    return latch_model.z_hook()


ZF = p.Z_COVER                     # front face of the tub, where the cover sits

def sol_ear_list():
    import latch_model as lm
    return lm.sol_ears()


# front cover screws (core coordinates), placed clear of the hook's swing (its lower arm
# and jaw swing up into the top-left corner as it opens), the sear's swing, the solenoid
# and its ears, the antenna and the latch switch.
HOOK_SPRING_BOSS = (-6.5, 22.5)     # up and right of the hook pivot, clear of the hook's swing and the lever's pocket;
                                    # the hook spring's fixed leg bears on its boss
FRONT_SCREWS = [HOOK_SPRING_BOSS, (X0 + 2.5, -14.0), (X0 + 2.5, Y0 + 2.5), (0.0, Y0 + 2.5), (X1 - 2.5, Y0 + 2.5), (X1 - 2.5, -20.0)]
SEAR_STOP_BOX = (32.8, X1, 10.0, 13.0)   # x0, x1, y0, y1 of the sear stop block on the right wall
SEAR_STOP_Z1 = 14.0                      # the sear's ear stops under it, the sear spring's leg rests on top
SOL_WIRE_XY, SOL_WIRE_D = (31.6, -13.1), 5.0   # solenoid and switch wires (four) through the bulkhead, in the board's
                                         # corner notch. Crimp the plug after threading them
SOL_PAD_GAP = 0.3                        # cover pad to the solenoid's front plate: fill with a 0.5 mm silicone or foam pad
# back lid screws: the four the receiver board's corner notches clear (y -12.5 and 22), plus two at the new bottom corners
BACK_SCREWS = [(X0 + 2.5, el.BAY_Y0 + 2.5), (X1 - 2.5, el.BAY_Y0 + 2.5), (X0 + 2.5, Y1 - 2.5), (X1 - 2.5, Y1 - 2.5),
               (X0 + 2.5, Y0 + 2.5), (X1 - 2.5, Y0 + 2.5)]


def box(x0, x1, y0, y1, z0, z1):
    return el.box(x0, x1, y0, y1, z0, z1)


def outline(o, z0, z1):
    """The box's plan (a plain rectangle), grown by o."""
    return box(X0 - o, X1 + o, Y0 - o, Y1 + o, z0, z1)


def bosses(points, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(points).circle(BOSS_D / 2).extrude(z1 - z0)


def insert_holes(points, z_face, depth, direction=-1):
    """Blind holes for heat-set inserts, drilled from z_face into the part."""
    if direction < 0:
        return cq.Workplane("XY").workplane(offset=z_face - depth).pushPoints(points).circle(INSERT_HOLE / 2).extrude(depth)
    return cq.Workplane("XY").workplane(offset=z_face).pushPoints(points).circle(INSERT_HOLE / 2).extrude(depth)


def tub():
    outer = outline(W, Z0, ZF).edges("|Z").fillet(3)
    t = outer.cut(outline(0, Z0 - 1, ZF + 1))
    # bulkhead = the latch base plate, across the whole inside, pod included
    t = t.union(outline(0, 0.0, p.BASE_T))
    # screw bosses with inserts: front (latch bay) and back (electronics bay)
    t = t.union(bosses(FRONT_SCREWS, p.BASE_T, ZF)).cut(insert_holes(FRONT_SCREWS, ZF, 6.5))
    t = t.union(bosses(BACK_SCREWS, Z0, Z0 + 8.0)).cut(insert_holes(BACK_SCREWS, Z0, 6.5, +1))
    # pin holes in the bulkhead: hardened dowels, blind (0.5 mm skin left) so
    # they can't walk out the back; press fit. Pawl: 3 mm in the 4 mm bulkhead
    P = p.pawl_pivot()
    t = t.cut(cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).center(*P).circle(1.5).extrude(p.BASE_T - HOOK_PIN_Z0))
    # catch: 4 mm pin in a 9 mm boss that stands 5 mm behind the bulkhead
    # (into the electronics bay; the board sits behind it), 8.5 mm of bearing
    t = t.union(cq.Workplane("XY").workplane(offset=-p.CATCH_REAR_BOSS).circle(p.CATCH_BOSS_D / 2).extrude(p.CATCH_REAR_BOSS + 0.1))
    t = t.cut(cq.Workplane("XY").workplane(offset=CATCH_PIN_Z0).circle(p.CATCH_PIN_D / 2).extrude(p.BASE_T - CATCH_PIN_Z0))
    # hook pivot: 4 mm stainless pin in a blind hole. The boss stands on the FRONT of the bulkhead, up to 0.5 mm behind
    # the hook plate (a rear boss hit the board in the electronics bay).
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
    # solenoid: the frame's back plate and its two ears sit in a 1.8 mm pocket in the
    # bulkhead, shaped to them, so it can't move sideways or along its axis; a pad on
    # the front cover clamps it into the pocket
    t = t.cut(sol_pocket())
    # wire pass-through for solenoid and switch
    t = t.cut(cq.Workplane("XY").center(*SOL_WIRE_XY).circle(SOL_WIRE_D / 2).extrude(p.BASE_T))
    # standoffs and peg for the receiver board
    t = board_mounts(t)
    # slots for the latch switch's two screws, with the nuts trapped behind
    t = t.cut(switch_slots())
    # USB-C charging port through the floor (core left wall), lined up with the board's connector
    t = t.cut(usb_port())
    # slot in the floor (the core left wall) that the hook's lower arm and jaw
    # swing through, and the fixed keeper below the floor that closes the jaw
    import latch_model as lm
    t = t.cut(hook_slot())
    t = t.union(lm.to_core(lm.keeper(lm.floor_y())))
    # small drain in the floor at the other end from the hook slot
    yd, zd = DRAIN_YZ
    t = t.cut(cq.Workplane("YZ", origin=(X0 + 0.1, 0, 0)).center(yd, zd).circle(1.5).extrude(-(W + 0.2)))
    # dogbone tab on top, centred over the jaw; the antenna's shelf and chimney
    t = t.union(lug())
    return antenna_mount(t)


DRAIN_YZ = (-27.0, (p.BASE_T + ZF) / 2)   # core y, z of the drain in the floor


def hook_slot():
    """Slot through the floor (core left wall) for the hook's lower arm and jaw,
    from the latched pose to the stop, in the hook's plane. The far end is the
    hook's stop."""
    import latch_model as lm
    zh = lm.z_hook()
    y0, y1 = HOOK_SLOT_Y
    return box(X0 - W - 1, X0 + 0.1, y0, y1, zh - 0.6, zh + p.HOOK_T + 0.6)


HOOK_SLOT_Y = (-7.6, Y1 + W + 1.0)   # core y range of the floor slot: from 0.6 mm past the latched arm, out
                                     # through the corner (the jaw's back passes the corner as the hook opens)


def sol_pocket():
    """Pocket in the bulkhead's front face for the frame's back plate and its two
    ears (2.2 mm of bulkhead left under it), 0.2 mm clear all round."""
    ax, az = p.SOL_AXIS
    fw, fh, fd = p.SOL_FRAME
    top = p.sol_frame_top()
    z0 = az - fd / 2 - 0.3
    pk = box(ax - fw / 2 - 0.2, ax + fw / 2 + 0.2, top - fh - 0.2, top + 0.2, z0, p.BASE_T + 0.1)
    for (hx, hy), side in sol_ear_list():
        x_edge = ax + side * fw / 2
        pk = pk.union(cq.Workplane("XY").workplane(offset=z0).center(hx, hy).circle(p.SOL_EAR_R + 0.2).extrude(p.BASE_T + 0.1 - z0))
        pk = pk.union(box(min(x_edge, hx), max(x_edge, hx), hy - p.SOL_EAR_R - 0.2, hy + p.SOL_EAR_R + 0.2, z0, p.BASE_T + 0.1))
    return pk


def sol_pad():
    """Pad on the front cover's inner face that clamps the solenoid's front plate."""
    ax, az = p.SOL_AXIS
    fw, fh, fd = p.SOL_FRAME
    top = p.sol_frame_top()
    zf = az + fd / 2 + SOL_PAD_GAP
    return box(ax - fw / 2 + 1.0, ax + fw / 2 - 0.5, top - fh + 0.5, top - 0.5, zf, ZF + 0.1).edges("|Z").fillet(1.0)


CHIM_D, CHIM_BORE = 15.0, 10.0   # chimney on the top face: the antenna (and its 8 mm hex, 9.2 across
                                 # the corners) drops in through the 10 mm bore from outside
CHIM_CB = (12.4, 5.0)            # counterbore for the cap's spigot: dia, depth
CAP_SPIGOT, CAP_BORE, CAP_TOP_WALL = 12.2, 8.6, 1.5
TIP_CLEAR = 0.5                  # over the tip of a +3 mm antenna


def cap_top():
    """Core x of the top of the antenna cap."""
    return el.ant_tip_x(el.ANT_L_TOL) + TIP_CLEAR + CAP_TOP_WALL


def chimney_top():
    """Core x of the chimney's top face: the cap is a hemisphere on it, flush."""
    return cap_top() - CHIM_D / 2


def _ax_rod(d, x0, h):
    y, z = el.ANT_YZ
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).circle(d / 2).extrude(h)


def antenna_mount(t):
    """Shelf for the SMA bulkhead (the hex seats under it, the washer and nut go
    on top; a D-hole stops it turning when the antenna is screwed on) and the
    chimney on the top face that the antenna's top stands in. The shelf runs
    from the bulkhead's back face to 1.7 mm short of a SETBACK 0 back lid."""
    y, z = el.ANT_YZ
    xs = el.shelf_x0()
    shelf = box(xs, xs + el.SHELF_T, Y0 - 0.1, y + 6.5, -19.0, 0.1)
    hole = _ax_rod(el.SMA_HOLE, xs - 1, el.SHELF_T + 2)
    flat = el.SMA_FLAT - el.SMA_HOLE / 2
    hole = hole.cut(box(xs - 2, xs + el.SHELF_T + 2, y - 5, y + 5, z + flat, z + 5))
    t = t.union(shelf).cut(hole)
    ct = chimney_top()
    t = t.union(_ax_rod(CHIM_D, X1 + W - 0.5, ct - (X1 + W - 0.5)))
    t = t.cut(_ax_rod(CHIM_BORE, X1 - 0.1, ct - X1 + 0.2))
    return t.cut(_ax_rod(CHIM_CB[0], ct - CHIM_CB[1], CHIM_CB[1] + 0.1))


def antenna_cap():
    """Dome that closes the chimney: a 15 mm hemisphere flush with it, on a
    12.2 mm spigot that pushes into the counterbore, held by a dab of
    silicone or glue (cut it to swap the antenna).
    Inside, an 8.6 mm bore with a rounded end clears the tip of a +3 mm
    antenna. Print it dome up."""
    y, z = el.ANT_YZ
    ct = chimney_top()
    sp0 = ct - CHIM_CB[1] + 0.2
    cap = _ax_rod(CAP_SPIGOT, sp0, ct - sp0 + 0.01)
    dome = cq.Workplane("XY").sphere(CHIM_D / 2).intersect(box(0, CHIM_D, -CHIM_D, CHIM_D, -CHIM_D, CHIM_D))
    cap = cap.union(dome.translate((ct, y, z)))
    xr = cap_top() - CAP_TOP_WALL - CAP_BORE / 2
    bore = _ax_rod(CAP_BORE, sp0 - 1, xr - sp0 + 1).union(cq.Workplane("XY").sphere(CAP_BORE / 2).translate((xr, y, z)))
    return cap.cut(bore)


LUG_HOLE_D = 10.0   # passes a girth-hitched bight of 5 mm 12-strand (or a 6 mm eye spliced in place)
LUG_LIG = 5.0       # ligament round the hole: the eye bears on the top one
LUG_NECK = LUG_HOLE_D + 2 * LUG_LIG
LUG_T = 10.0        # tab thickness front to back, where the eye bears (was the full 40 mm box depth)
LUG_ROOT_R = 6.0    # concave root fillets, left and right
LUG_EDGE_R = 2.0    # rounds on the hole and crown edges, so the rope bends over a radius
LUG_X = p.to_hang((0.0, p.JAW_LINE_Y))[0]  # hang x: straight over the shackles' seat in the jaw, so the box hangs plumb


def lug_z():
    """Tab centred front to back on the hook's plane, where the line load acts,
    so the box hangs plumb under load."""
    import latch_model as lm
    return lm.z_hook() + p.HOOK_T / 2


def top_y():
    """Hang y of the outside of the top wall (the core right wall)."""
    return p.to_hang((X1 + W, 0.0))[1]


def lug_hole_y():
    """Hang y of the tab's hole."""
    return top_y() + 7.0


def lug():
    """Dogbone tab on top of the tub, for a spliced eye in 12-strand HMPE.
    Front view: a 20 mm neck with a 10 mm hole and 6 mm root fillets. Side
    view: 10 mm thick at the crown where the eye bears, widening at 45 deg
    toward the back so it lands over the bulkhead and the electronics bay (the load
    goes into the bulkhead and walls, not into bending the 2 mm top wall) and
    prints without support. The eye passes through the hole (front to back)
    and sits on the crown. Drawn in hang coordinates, then turned into core."""
    import latch_model as lm
    y0 = top_y()
    hc = lug_hole_y()
    zc = lug_z()
    za, zb = zc - LUG_T / 2, zc + LUG_T / 2
    top = hc + LUG_NECK / 2
    zlo, zhi = Z0, ZF
    # front view profile, extruded over the whole flare depth
    wp = cq.Workplane("XY").workplane(offset=zlo)
    front = wp.center(0, (y0 - 1 + hc) / 2).rect(LUG_NECK, hc - y0 + 1).extrude(zhi - zlo)
    front = front.union(wp.center(0, hc).circle(LUG_NECK / 2).extrude(zhi - zlo))
    for sgn in (-1, 1):
        x_in, x_out = sgn * LUG_NECK / 2, sgn * (LUG_NECK / 2 + LUG_ROOT_R)
        blk = box(min(x_in, x_out), max(x_in, x_out), y0 - 1, y0 + LUG_ROOT_R, zlo, zhi)
        cut = cq.Workplane("XY").workplane(offset=zlo - 1).center(x_out, y0 + LUG_ROOT_R).circle(LUG_ROOT_R).extrude(zhi - zlo + 2)
        front = front.union(blk.cut(cut))
    # side view: 10 mm at the crown. The back face slopes at 45 deg down into the
    # top wall (over the bulkhead and electronics bay), so the tab prints with no
    # support with the tub on its back; the front face is vertical with a
    # concave flare onto the front rim.
    X = LUG_NECK / 2 + LUG_ROOT_R + 1
    zr = za - (top - (y0 - 1))
    side = (cq.Workplane("YZ", origin=(-X, 0, 0))
            .polyline([(y0 - 1, zr), (top + 1, za + 1), (top + 1, zb), (y0 - 1, zb)]).close().extrude(2 * X))
    rf = min(hc - y0, zhi - zb)          # front flare: lands on the front rim
    ff = box(-X, X, y0 - 1, y0 + rf, zb, zb + rf)
    ff = ff.cut(cq.Workplane("YZ", origin=(-X - 1, 0, 0)).center(y0 + rf, zb + rf).circle(rf).extrude(2 * X + 2))
    side = side.union(ff)
    body = front.intersect(side)
    body = body.cut(cq.Workplane("XY").workplane(offset=zlo - 1).center(0, hc).circle(LUG_HOLE_D / 2).extrude(zhi - zlo + 2))
    # round the edges of the hole and the crown, where the rope bends
    sel = []
    for f in body.faces().vals():
        if f.geomType() != "CYLINDER":
            continue
        ax = f._geomAdaptor().Cylinder()
        loc, rad = ax.Location(), ax.Radius()
        if abs(loc.X()) < 1e-3 and abs(loc.Y() - hc) < 1e-3 and (abs(rad - LUG_HOLE_D / 2) < 1e-3 or abs(rad - LUG_NECK / 2) < 1e-3):
            sel += [e for e in f.Edges() if e.geomType() != "LINE"]
    try:
        body = body.newObject(sel).fillet(LUG_EDGE_R)
    except Exception:
        body = body.newObject(sel).chamfer(LUG_EDGE_R * 0.75)
    return lm.to_core(body.translate((LUG_X, 0, 0)))


def board_mounts(t):
    """Two standoffs with M2 heat-set inserts (3.2 mm holes, 4 mm deep) and a peg
    with a shoulder, on the bulkhead's back face."""
    g = el.BOARD_GAP
    at = lambda q, z: cq.Workplane("XY").workplane(offset=z).center(*q)
    for q in el.BOARD_SCREWS:
        t = t.union(at(q, -g).circle(M2_STANDOFF_D / 2).extrude(g + 0.1))
    for q in el.BOARD_SCREWS:
        t = t.cut(at(q, -g).circle(M2_INSERT_HOLE / 2).extrude(4.0))
    t = t.union(at(el.BOARD_PEG, -g).circle(2.2).extrude(g + 0.1))
    return t.union(at(el.BOARD_PEG, el.BOARD_Z - 0.4).circle(1.0).extrude(el.BOARD_T + 0.5))


M2_STANDOFF_D, M2_INSERT_HOLE = 6.0, 3.2


def switch_slots():
    import latch_model as lm
    nw, nd = p.SW_NUT
    out = None
    for u in (lm.SW_U1, lm.SW_U1 + p.SW_HOLES):
        a, b = lm.sw_xy(u, -p.SW_ADJ), lm.sw_xy(u, p.SW_ADJ)
        s = lm.slot2d(cq.Workplane("XY").workplane(offset=-0.1), a, b, 2.3).extrude(p.BASE_T + 0.2)
        # nut slot: flat sides along the slot, so the nut can't turn
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        s = s.union(cq.Workplane("XY").workplane(offset=-0.1).center((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    .transformed(rotate=(0, 0, ang)).rect(2 * p.SW_ADJ + 4.8, nw).extrude(nd + 0.1))
        out = s if out is None else out.union(s)
    return out


def usb_centre():
    return el.USB_YZ  # y, z of the USB-C receptacle centre


def usb_port():
    yc, zc = usb_centre()
    # 13 x 7.2 for the plug's overmold, as on the transmitter
    port = cq.Workplane("YZ", origin=(X0 - W - 0.1, 0, 0)).center(yc, zc).slot2D(13.0, 7.2).extrude(W + 0.2)
    # the board's USB shell stands 0.07 mm past the inner wall: a 0.6 mm deep channel
    # from the port to the back rim lets the board drop straight in
    return port.union(box(X0 - 0.6, X0 + 0.1, yc - 5.1, yc + 5.1, Z0 - 0.1, zc + 2.2))


def front_cover():
    c = outline(W, ZF, ZF + p.COVER_T).edges("|Z").fillet(3)
    # countersunk clearance holes
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).pushPoints(FRONT_SCREWS).circle(SCREW_CLEAR / 2).extrude(p.COVER_T))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T - 1.7).pushPoints(FRONT_SCREWS).circle(3.0).extrude(1.8))
    # pad that clamps the solenoid into its pocket in the bulkhead
    c = c.union(sol_pad())
    # blind holes for the front ends of the pins (3 mm deep)
    P = p.pawl_pivot()
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).center(*P).circle(1.6).extrude(p.COVER_T))  # pawl pin runs through: it carries the manual lever
    c = c.cut(manual_pocket())
    # sear pin: a pillar down to just in front of the sear spring, blind hole up into the cover
    import latch_model as lm
    S = p.SEAR_S
    zp = lm.z_sear() + p.SEAR_T + 0.3 + p.SSPRING_WIRE * p.SSPRING_TURNS + 0.2
    c = c.union(cq.Workplane("XY").workplane(offset=zp).center(*S).circle(2.8).extrude(ZF - zp + 0.5))
    c = c.cut(cq.Workplane("XY").workplane(offset=zp).center(*S).circle(1.5 + PIN_CLR).extrude(ZF + 3.0 - zp))
    # catch return spring: pocket round the catch pin, clear of the throat, with
    # a hole for the spring's fixed leg. A 5 mm boss on the outside gives the
    # 4 mm catch pin 5.8 mm of bearing past the pocket: 8.5 mm blind hole. The
    # boss is 8 mm round so the spring's leg comes out of its slot beside it
    c = c.union(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T).circle(p.CATCH_COVER_BOSS_D / 2).extrude(p.CATCH_COVER_BOSS))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).circle(p.CSPRING_POCKET_R).extrude(p.CSPRING_POCKET_D))
    c = c.cut(cq.Workplane("XY").workplane(offset=ZF).circle(p.CATCH_PIN_D / 2 + PIN_CLR).extrude(catch_cover_hole()))
    c = c.cut(catch_spring_slot())
    # hook pivot pin, 4 mm, front end: blind hole in a 5 mm boss. Since the latch
    # stands on its end the hook pin carries about 1.1 x the line load (it was 0.54),
    # so it gets the same 7 mm of bearing in the cover as the catch pin
    c = c.union(cq.Workplane("XY").workplane(offset=ZF + p.COVER_T).center(*p.HOOK_PIVOT).circle(4.5).extrude(HOOK_COVER_BOSS))
    return c.cut(cq.Workplane("XY").workplane(offset=ZF).center(*p.HOOK_PIVOT).circle(2.0 + PIN_CLR).extrude(HOOK_PIN_Z1 - ZF))


PIN_CLR = 0.1                       # cover holes 0.2 mm over the pins (press fit in the bulkhead only), so the
                                    # cover drops onto all of them at once
HOOK_COVER_BOSS = 5.0               # boss on the front of the cover round the hook pin's front end
HOOK_PIN_L = 30.0                   # 4 x 30 hardened dowel
HOOK_PIN_Z1 = HOOK_PIN_Z0 + HOOK_PIN_L + 0.1   # end of its blind hole in the cover boss


def catch_cover_hole():
    """Depth of the catch pin's blind hole in the front cover (0.5 mm skin)."""
    return p.COVER_T + p.CATCH_COVER_BOSS - 0.5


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
    """Back lid with the battery's cradle (low ribs round the cell and a clip at
    each end; 1 mm foam tape under it) and the two LED light pipes' tubes."""
    lid = outline(W, Z0 - W, Z0).edges("|Z").fillet(3)
    x, y, z = el.BATT
    w, h, t = el.BATT_DIM
    g, r, hr = 0.4, 1.2, 3.5                      # gap to the cell, rib thickness, rib height
    zb = Z0 - 0.1
    for x0, x1, y0, y1 in [(x + 4, x + w - 4, y - g - r, y - g), (x + 4, x + w - 4, y + h + g, y + h + g + r),
                           (x + w + g, x + w + g + r, y + 5, y + h - 5), (x - g - r, x - g, y + 20, y + h - 4)]:
        lid = lid.union(box(x0, x1, y0, y1, zb, Z0 + hr))
    # clips: 1.4 mm arms with a 0.9 mm barb over the cell's ends
    top = z + t + 0.3
    for xe, s, yc in [(x - g, -1, BATT_CLIP_Y[0]), (x + w + g, +1, BATT_CLIP_Y[1])]:
        prof = [(xe, zb), (xe, top), (xe - s * (g + 0.9), top + 0.4), (xe - s * (g + 0.9), top + 0.8), (xe + s * 0.4, top + 1.9),
                (xe + s * 1.4, top + 1.9), (xe + s * 1.4, zb)]
        lid = lid.union(cq.Workplane("XZ", origin=(0, yc + 4, 0)).polyline(prof).close().extrude(8.0))
    # tubes that hold the light pipes square over D3 and D4 (they stop short of C19's can)
    (xa, ya), (xb, yb) = el.LEDS
    lid = lid.union(box(xb - 1.9, xa + 1.9, min(ya, yb) - 1.9, max(ya, yb) + 1.75, zb, PIPE_TUBE_Z))
    for q in el.LEDS:
        lid = lid.cut(cq.Workplane("XY").workplane(offset=Z0 - W - 0.1).center(*q).circle(el.PIPE_D / 2 + 0.05).extrude(30))
    return lid.cut(cq.Workplane("XY").workplane(offset=Z0 - W).pushPoints(BACK_SCREWS).circle(SCREW_CLEAR / 2).extrude(W))


BATT_CLIP_Y = (-3.0, 5.0)           # core y of the clips: clear of C19, the plugs and the lid's bosses
PIPE_TUBE_Z = Z0 + 10.0


def pins():
    """Hardened steel dowels, bulkhead to cover: catch 4 x 36, hook 4 x 30,
    pawl and sear 3 mm."""
    P = p.pawl_pivot()
    catch_pin = cq.Workplane("XY").workplane(offset=CATCH_PIN_Z0).circle(p.CATCH_PIN_D / 2).extrude(p.CATCH_PIN_L)
    hook_pin = cq.Workplane("XY").workplane(offset=HOOK_PIN_Z0).center(*p.HOOK_PIVOT).circle(2.0).extrude(HOOK_PIN_L)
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
    """Width, height and depth of the closed box as it hangs (tab and antenna dome not included)."""
    return (Y1 - Y0 + 2 * W, X1 - X0 + 2 * W, ZF + p.COVER_T - (Z0 - W))


if __name__ == "__main__":
    import os

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    for name, fn in [("housing_tub", tub), ("housing_front_cover", front_cover), ("housing_back_lid", back_lid),
                     ("housing_antenna_cap", antenna_cap)]:
        cq.exporters.export(fn(), os.path.join(out, f"{name}.stl"))
    print("outer", [round(v, 1) for v in outer_size()])
