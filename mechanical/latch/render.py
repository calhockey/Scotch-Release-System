"""Render the latch model to PNG with a small numpy z-buffer rasteriser
(no OpenGL needed, so it runs headless)."""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import latch_model as lm

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "renders")


def tessellate(shape, tol=0.08):
    if isinstance(shape, tuple):  # already (verts, tris)
        return shape
    verts, tris = shape.tessellate(tol, 0.3)
    v = np.array([[q.x, q.y, q.z] for q in verts], float)
    t = np.array(tris, int)
    return v, t


def hang_pts(v):
    """Core coordinates to hang coordinates (as the box hangs, Y up): every
    part is modelled in core coordinates and shown hanging."""
    import params as p
    v = np.asarray(v, float)
    hx, hy = p.HOOK_PIVOT
    a = math.radians(p.HANG)
    c, s = math.cos(a), math.sin(a)
    out = v.copy()
    out[..., 0] = hx + (v[..., 0] - hx) * c - (v[..., 1] - hy) * s
    out[..., 1] = hy + (v[..., 0] - hx) * s + (v[..., 1] - hy) * c
    return out


def H(xh, yh, z):
    """A label point given in hang coordinates, as core coordinates."""
    import params as p
    return (*p.to_core((xh, yh)), z)


def view_matrix(azim, elev):
    """Camera rows (right, up, toward-camera). Y is up (gravity is -Y);
    azim 0 / elev 0 looks at the plate face from +Z."""
    a, e = math.radians(azim), math.radians(elev)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    up = np.array([0, 1.0, 0])
    x = np.cross(up, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    return np.stack([x, y, d])


def render(parts, path, view=(0, 0), size=(1600, 1200), title=None, labels=None, frame=None, frame_hang=None):
    """Parts, labels and frame are in core coordinates and are shown hanging
    (hang coordinates, Y up). frame_hang is a frame given in hang coordinates."""
    R = view_matrix(*view)
    meshes = []
    for name, shape, rgb, alpha in parts:
        v, t = tessellate(shape)
        if len(t) == 0:
            continue
        meshes.append((name, hang_pts(v) @ R.T, t, np.array(rgb), alpha))
    if frame_hang is not None:
        allv = np.asarray(frame_hang, float) @ R.T
    else:
        allv = np.concatenate([m[1] for m in meshes]) if frame is None else hang_pts(frame) @ R.T
    lo, hi = allv.min(0), allv.max(0)
    W, H = size
    pad = 0.08
    scale = min(W * (1 - 2 * pad) / (hi[0] - lo[0]), H * (1 - 2 * pad) / (hi[1] - lo[1]))
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2

    def to_px(v):
        return np.stack([W / 2 + (v[:, 0] - cx) * scale, H / 2 - (v[:, 1] - cy) * scale, v[:, 2]], 1)

    zbuf = np.full((H, W), -np.inf)
    img = np.ones((H, W, 3)) * np.array([0.97, 0.97, 0.96])
    light = np.array([-0.35, 0.45, 0.82])
    light /= np.linalg.norm(light)
    # opaque first, then translucent
    for name, v, t, rgb, alpha in sorted(meshes, key=lambda m: m[4] < 1):
        P = to_px(v)
        tri = P[t]
        n = np.cross(v[t][:, 1] - v[t][:, 0], v[t][:, 2] - v[t][:, 0])
        nn = np.linalg.norm(n, axis=1, keepdims=True)
        nn[nn == 0] = 1
        n = n / nn
        shade = 0.38 + 0.62 * np.abs(n @ light)
        for k in range(len(t)):
            a, b, c = tri[k]
            xmin = max(int(math.floor(min(a[0], b[0], c[0]))), 0)
            xmax = min(int(math.ceil(max(a[0], b[0], c[0]))), W - 1)
            ymin = max(int(math.floor(min(a[1], b[1], c[1]))), 0)
            ymax = min(int(math.ceil(max(a[1], b[1], c[1]))), H - 1)
            if xmin > xmax or ymin > ymax:
                continue
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            xs, ys = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
            w0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
            w1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
            w2 = 1 - w0 - w1
            m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any():
                continue
            z = w0 * a[2] + w1 * b[2] + w2 * c[2]
            sub = zbuf[ymin : ymax + 1, xmin : xmax + 1]
            vis = m & (z > sub)
            if not vis.any():
                continue
            col = np.clip(rgb * shade[k], 0, 1)
            region = img[ymin : ymax + 1, xmin : xmax + 1]
            if alpha >= 1:
                sub[vis] = z[vis]
                region[vis] = col
            else:
                region[vis] = region[vis] * (1 - alpha) + col * alpha
    # simple edge darkening from depth discontinuities
    zb = np.where(np.isfinite(zbuf), zbuf, zbuf[np.isfinite(zbuf)].min() - 50)
    gx = np.abs(np.diff(zb, axis=1, prepend=zb[:, :1]))
    gy = np.abs(np.diff(zb, axis=0, prepend=zb[:1, :]))
    edge = (gx + gy) > (1.2 / scale * 4)
    img[edge] *= 0.35
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 30)
        small = ImageFont.truetype("DejaVuSans.ttf", 24)
    except OSError:
        font = small = ImageFont.load_default()
    if title:
        d.text((30, 24), title, fill=(30, 30, 30), font=font)
    if labels:
        for text, xyz in labels:
            q = to_px((hang_pts(np.array([xyz], float)) @ R.T))[0]
            d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=(200, 30, 30))
            bb = d.textbbox((q[0] + 12, q[1] - 14), text, font=small)
            d.rectangle([bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3], fill=(255, 255, 255), outline=(120, 120, 120))
            d.text((q[0] + 12, q[1] - 14), text, fill=(20, 20, 20), font=small)
    if path is None:
        return im
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    print("wrote", path)
    return im


def box_views():
    import electronics as el
    import housing as hs
    import params as p

    skip = ("webbing", "base_plate", "bottom_wall", "cover_plate", "pivots")
    latch = [q for q in lm.build("latched") if not q[0].startswith(skip)]
    inside = latch + [(n, s.val(), c, 1.0) for n, s, c in el.parts()]
    inside += [("pins", hs.pins().val(), (0.62, 0.64, 0.68), 1.0), ("inserts", hs.inserts().val(), (0.8, 0.6, 0.25), 1.0)]
    tub = ("tub", hs.tub().val(), (0.2, 0.22, 0.26), 1.0)
    shell = [("tub", hs.tub().val(), (0.55, 0.7, 0.85), 0.22),
             ("front_cover", hs.front_cover().val(), (0.55, 0.7, 0.85), 0.18),
             ("back_lid", hs.back_lid().val(), (0.55, 0.7, 0.85), 0.18)]
    Wd, Ht, D = hs.outer_size()
    title = f"Receiver box, {Wd:.0f} wide x {Ht:.0f} tall x {D:.0f} deep, tab over the jaw, antenna inside"
    tab = H(hs.LUG_X, hs.lug_hole_y() + 8, hs.lug_z())
    ant = lambda x: (x, el.ANT_YZ[0], el.ANT_YZ[1])   # a point on the antenna's axis (core)
    cap = ("antenna_cap", hs.antenna_cap().val(), (0.55, 0.7, 0.85), 0.22)
    # exploded: front cover forward, back lid and battery back
    dz = 28.0
    expl = [tub] + [q for q in inside if q[0] not in ("lipo_1500mAh",)]
    expl += [("front_cover", hs.front_cover().translate((0, 0, dz)).val(), (0.85, 0.85, 0.82), 1.0)]
    expl += [("back_lid", hs.back_lid().translate((0, 0, -dz)).val(), (0.85, 0.85, 0.82), 1.0)]
    expl += [("antenna_cap", hs.antenna_cap().translate((15, 0, 0)).val(), (0.85, 0.85, 0.82), 1.0)]
    expl += [(n, s.translate((0, 0, -dz / 2)).val(), c, 1.0) for n, s, c in el.parts() if n == "lipo_1500mAh"]
    render(expl, os.path.join(RENDERS, "housing_exploded.png"), view=(-145, 22),
           title="PETG housing, exploded: back lid, tub with bulkhead, front cover (M3 into brass inserts)",
           labels=[("back lid + gasket", (el.X0 + 8, el.Y0 + 5, el.Z0 - dz)),
                   ("tub (bulkhead = latch base)", (el.X0, el.Y0, el.Z0 + 5)),
                   ("dogbone tab", tab),
                   ("antenna chimney + cap", ant(hs.cap_top() + 14)),
                   ("1500 mAh LiPo", (el.BATT[0] + 40, el.BATT[1] + 28, el.Z0 - dz / 2))])
    yc, zc = hs.usb_centre()
    render([tub] + [q for q in inside if q[0].startswith(("heltec", "usb"))], os.path.join(RENDERS, "housing_usb.png"),
           view=(-150, -35), size=(1300, 1100), title="USB-C charging port in the floor (faces down), recessed for a dust plug",
           labels=[("USB-C port", (el.X0 - el.WALL, yc, zc)), ("Heltec V4", (el.BOARD[0] + 30, el.BOARD[1] + 20, el.BOARD[2]))])
    render([tub] + [q for q in inside if q[0] not in ("lipo_1500mAh",) and not q[0].startswith(("heltec", "usb", "cap", "boost"))],
           os.path.join(RENDERS, "housing_front_open.png"), view=(-20, 18), size=(1500, 1300),
           title="Tub with the front cover off: latch bay (wet, drains through the hook slot)",
           labels=[("hook pivot, 4 mm pin", (*lm.p.HOOK_PIVOT, hs.ZF + 2)),
                   ("M3 insert", (hs.FRONT_SCREWS[3][0], hs.FRONT_SCREWS[3][1], hs.ZF)),
                   ("twin catch plates", (8, -9, p_stack())),
                   ("hook jaw and keeper", H(p.JAW_C[0] + 2, p.JAW_C[1] - 8, 12)),
                   ("Adafruit 412 in its pocket", (p.SOL_AXIS[0] - 3, p.sol_frame_top() - 20, hs.ZF - 4)),
                   ("dogbone tab", tab)])
    labels = [
        ("Heltec V4 (behind latch)", (el.BOARD[0] + 50, el.BOARD[1] + 20, el.BOARD[2])),
        ("1500 mAh LiPo (back)", (el.BATT[0] + 48, el.BATT[1] + 30, el.BATT[2])),
        ("54 mm antenna, inside", ant(25)),
        ("antenna cap", ant(hs.cap_top())),
        ("1000 uF cap + boost", (el.CAP_X + 18, el.BOARD[1] + el.BOARD_DIM[1] + 6, el.BOARD[2] + 5)),
        ("latch", (13, -9, p_stack())),
        ("hook jaw (highline joint)", H(p.JAW_C[0], p.JAW_C[1], 10)),
        ("Adafruit 412 solenoid", (p.SOL_AXIS[0] + 7, p.sol_frame_top() - 22, p.SOL_AXIS[1] + 8)),
    ]
    render(inside + shell + [cap], os.path.join(RENDERS, "box_iso.png"), view=(-35, 25), title=title, labels=labels)
    # the antenna inside: back lid off, looking in from the back right
    ant_parts = [q for q in inside if q[0].startswith(("sma_", "antenna_", "lipo", "heltec", "cap_", "boost"))]
    xs = el.shelf_x0()
    render([("tub", hs.tub().val(), (0.55, 0.7, 0.85), 0.35), cap] + ant_parts,
           os.path.join(RENDERS, "antenna_inside.png"), view=(150, 18), size=(1400, 1300),
           title="54 mm antenna inside (back lid off), its top under a domed cap",
           labels=[("antenna cap (silicone-bedded)", ant(hs.cap_top() - 2)),
                   ("chimney", (el.X1 + el.WALL + 6, el.ANT_YZ[0] - 7.5, el.ANT_YZ[1])),
                   ("Taoglas TI.08.C.0111", ant(22)),
                   ("shelf, nut on top", (xs + 2, el.ANT_YZ[0] + 5, el.ANT_YZ[1] - 5)),
                   ("CAB.011 bulkhead + tail", ant(xs - 12)),
                   ("1500 mAh LiPo", (el.BATT[0] + 30, el.BATT[1] + 10, el.BATT[2])),
                   ("board", (el.BOARD[0] + 45, el.BOARD[1] + 3, el.BOARD[2]))])
    render(inside, os.path.join(RENDERS, "box_front.png"), view=(-90, 0), size=(1400, 1100),
           title="Side view from the left, shell hidden: latch, then board, then battery",
           labels=[("1500 mAh LiPo", (el.BATT[0] + 2, -20, el.BATT[2] + 4)),
                   ("Heltec V4", (el.BOARD[0] + 3, -20, el.BOARD[2] + 3)),
                   ("1000 uF cap + boost", (el.BOARD[0] + 40, -20, el.BOARD[2] + 6)),
                   ("antenna", ant(30)),
                   ("soft shackles in the jaw", H(-15, p.JAW_C[1], p_stack() - 6)),
                   ("Adafruit 412", (p.SOL_AXIS[0], -20, p.SOL_AXIS[1]))])


def _panels(images, captions, path, head=None):
    """Lay rendered panels side by side with a caption over each."""
    font = ImageFont.truetype("DejaVuSans.ttf", 24)
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    top = 60 if head else 0
    W = sum(im.size[0] for im in images)
    H = max(im.size[1] for im in images) + 54 + top
    out = Image.new("RGB", (W, H), (247, 247, 245))
    d = ImageDraw.Draw(out)
    if head:
        d.text((24, 16), head, fill=(25, 25, 25), font=big)
    x = 0
    for im, cap in zip(images, captions):
        out.paste(im, (x, 54 + top))
        d.text((x + 24, top + 14), cap, fill=(40, 40, 40), font=font)
        x += im.size[0]
    out.save(path)
    print("wrote", path)


def detail_views():
    """Close-ups of the sear stage (2026-12-21), the manual release and the
    spring anchors."""
    import anim
    import housing as hs
    import params as p

    base = anim.meshes()

    def posed(**k):
        st = dict(phi=0.0, pawl=0.0, sear=0.0, lever=0.0, plunger=0.0, coil=False, sh=anim.S0)
        st.update(k)
        return anim.pose(base, st)[0]

    S, P, Q = p.SEAR_S, p.pawl_pivot(), p.sear_geometry()[4]
    cx, cy = p.tail_corner()
    zf = np.array([[p.SEAR_ARM_X0 - 8, p.SOL_TOP_Y - 3, 0], [S[0] + 8, max(cy, p.SEAR_ARM_Y[1]) + 4, 25]])
    see = lambda parts: [(n, m, c, 0.45 if n == "sear" else a) for n, m, c, a in parts if n not in anim.ZOOM_HIDE]
    trip = p.sear_trip_travel()
    poses = [("Latched: the roller sits on the tail's ledge", dict(), True),
             (f"FIRE: plunger up {trip:.1f} mm, the roller tips over the corner", dict(plunger=trip, sear=lm.sear_from_plunger(trip), coil=True), False),
             ("The load opens the pawl and pushes the sear aside", dict(plunger=p.SOL_STOP, pawl=8.0, sear=lm.sear_rest(8.0), coil=True), False)]
    ul = p.sear_geometry()[1]
    labels = [("bearing roller", (Q[0] + 1.2, Q[1] + 1.2, 25)), ("ledge", (cx - 1.6 * ul[0], cy - 1.6 * ul[1] - 0.3, 25)),
              ("sear pivot", (S[0] - 1.0, S[1] - 1.0, 25)), ("nub", (p.SOL_X, p.SEAR_NUB_Y + 0.3, 25)),
              ("push cap", (p.SOL_AXIS[0], p.SEAR_NUB_Y - 3.0, 25)), ("rear pawl", (P[0] + 10, P[1] + 1.2, 25)),
              ("sear dowel", (*lm.sear_dowel_xy(), 25))]
    ims = [render(see(posed(**k)), None, view=(0, 0), size=(820, 700), frame=zf, labels=labels if lab else None) for _, k, lab in poses]
    _panels(ims, [c for c, _, _ in poses], os.path.join(RENDERS, "sear_stage.png"),
            head="Sear stage, front view: front pawl hidden, sear see-through (green)")

    # manual release: cover translucent, lever at rest and pulled
    cover = ("front_cover", hs.front_cover().val(), (0.9, 0.9, 0.86), 0.35)
    frame = np.array([[p.PLATE_X[0] - 5, p.PLATE_Y[1] + 4, 0], [p.PLATE_X[1] + 4, p.PLATE_Y[0] - 4, 25]])
    solid = lambda parts: [(n, m, c, 1.0 if n == "manual_lever" else a) for n, m, c, a in parts if not n.startswith("shackles")]
    rest = solid(posed()) + [cover]
    lam = p.MAN_TRAVEL
    pulled = posed(lever=lam, pawl=p.PAWL_RELEASE_ROT, sear=max(lm.sear_rest(p.PAWL_RELEASE_ROT), lm.sear_from_lever(lam)))
    pulled = solid(pulled) + [cover]
    tp = lm.trip_pin_xy()
    labs = [("pull the tab toward the middle", (P[0] - p.MAN_L, P[1] - 4.0, 30)), ("trip pin", (tp[0], tp[1], 30)),
            ("pivot: pawl pin", (P[0], P[1], 30))]
    ims = [render(rest, None, view=(0, 0), size=(900, 640), frame=frame, labels=labs),
           render(pulled, None, view=(0, 0), size=(900, 640), frame=frame)]
    _panels(ims, ["At rest: flush in its pocket on the front cover", f"Pulled {lam:.0f} deg: the pin lifts the sear, the load opens the pawl"],
            os.path.join(RENDERS, "manual_release_front.png"), head="Manual release (red lever) works through the sear")

    # spring anchors
    H = p.HOOK_PIVOT
    labs = [("pawl spring", (P[0] - 2.2, P[1] + 2.2, 30)), ("hook spring", (H[0] - 2.6, H[1] + 2.6, 30)),
            ("catch spring", (0.0, -2.75, 30)), ("sear spring", (S[0] - 1.7, S[1] - 1.7, 30))]
    sp = [q for q in posed() if not q[0].startswith(("shackles", "manual_lever"))]
    render(sp, os.path.join(RENDERS, "springs_anchors.png"), view=(0, 0), size=(1300, 900), frame=frame, labels=labs,
           title="The four torsion springs (fixed legs on the tub or cover)")


def tab_views():
    """The dogbone tab (2026-12-21): iso, front and side, top of the box."""
    import housing as hs

    parts = [("tub", hs.tub().val(), (0.55, 0.6, 0.68), 1.0), ("cover", hs.front_cover().val(), (0.85, 0.85, 0.82), 1.0),
             ("lid", hs.back_lid().val(), (0.4, 0.42, 0.48), 1.0), ("antenna_cap", hs.antenna_cap().val(), (0.85, 0.85, 0.82), 1.0)]
    top = hs.top_y()
    fr = np.array([[hs.LUG_X - 30, top - 18, -25], [hs.LUG_X + 30, top + 21, 30]])
    ims = [render(parts, None, view=v, size=(720, 520), frame_hang=fr) for v in ((-35, 25), (0, 0), (-90, 0))]
    _panels(ims, ["Iso", f"Front: {hs.LUG_HOLE_D:.0f} mm hole, {hs.LUG_NECK:.0f} mm wide",
                  f"Side: {hs.LUG_T:.0f} mm crown, 45 deg back, no supports"],
            os.path.join(RENDERS, "dogbone_tab.png"), head="Top of the box: dogbone tab for a spliced 12-strand eye, centred over the hook; antenna dome beside it")


def p_stack():
    import params as p

    return p.STACK_T


def main():
    import params as p

    E = p.notch_point()
    P = p.pawl_pivot()
    T = p.pawl_tail()
    bx, by = p.bar_closed()
    zc = p.Z_CATCH + p.PAWL_T
    jx, jy = p.JAW_C
    zf = p.Z_COVER
    hp = p.HOOK_PIVOT
    labels = [
        ("twin catch plates", (3, -9, zf)),
        ("pawl", (P[0] + 9, P[1] - 2.5, zc)),
        ("Adafruit 412 solenoid (push)", (p.SOL_AXIS[0] + 7, p.sol_frame_top() - 12, p.SOL_AXIS[1] + 8.5)),
        ("latch switch", (-16, 21, p.BASE_T + 6.5)),
        ("hook pivot (4 mm pin)", (hp[0], hp[1] - 3, zf)),
        ("tail roller in the catch", (bx, by, zf)),
        ("stainless hook jaw", H(jx - 12, jy - 2, zf)),
        ("keeper", H(jx + 10, jy + 3, zf)),
        ("2 soft shackles (end on)", H(jx + 9, jy - 7, zf)),
    ]
    latched = [q for q in lm.build("latched") if not q[0].startswith("webbing")]
    released = [q for q in lm.build("released") if not q[0].startswith("webbing")]
    fr = np.array([[-62, 62, 0], [28, -68, 25]])     # hang coordinates
    render(latched, os.path.join(RENDERS, "front_latched.png"), view=(0, 0), size=(1100, 1450),
           title="Latched, cover off: the catch holds the hook's tail", labels=labels, frame_hang=fr)
    render(released, os.path.join(RENDERS, "front_released.png"), view=(0, 0), size=(1100, 1450),
           title="Released: catch turned, hook open, shackles dropped", frame_hang=fr)
    render(lm.build("latched", with_cover=True), os.path.join(RENDERS, "iso_latched.png"),
           view=(-40, 22), title="Latched, cover translucent: the jaw holds the shackles at a highline joint")
    render([q for q in lm.build("latched") if not q[0].startswith(("webbing", "shackles"))], os.path.join(RENDERS, "iso_mechanism.png"),
           view=(-28, 30), title="Mechanism (cover off): hook, tail roller, catch, pawl, sear, Adafruit 412 solenoid")
    box_views()
    detail_views()
    tab_views()


if __name__ == "__main__":
    if sys.argv[1:] == ["details"]:
        detail_views()
    elif sys.argv[1:] == ["tab"]:
        tab_views()
    else:
        main()
