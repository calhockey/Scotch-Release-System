"""Looping animation of the hook release: attach, release, reattach, release.

Each part is tessellated once and then moved rigidly per frame, so the
whole loop renders in a minute or two. Writes renders/latch_cycle.gif (and
.mp4 when ffmpeg is installed).

The poses are kinematic, not simulated:
- the hook turns about its pivot; its tail roller sits in the catch's
  radial slot, so the catch angle follows the roller (params.catch_for_hook)
  until the roller leaves the catch;
- while the catch is turned away from latched, the pawl tip rides on the
  catch rim, lifted by the notch depth, and the sear's roller rides on the
  pawl tail (latch_model.sear_rest);
- on FIRE the plunger lifts the sear's trip arm; once the roller is over the
  corner of the tail ledge the line load opens the pawl, the tail cams the
  sear aside, the hook turns open and the shackles slide off the jaw;
- the second release is the manual one: the lever's trip pin lifts the
  sear's standing dowel instead of the plunger.
"""

import math
import os
import shutil
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import ImageDraw, ImageFont, Image

import latch_model as lm
import params as p
import render as rd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_GIF = os.path.join(rd.RENDERS, "latch_cycle.gif")
SIZE = (1340, 960)   # main view 900 wide on the left, sear close-up and status on the right
MAIN = (900, 960)
ZOOM = (420, 430)
ZOOM_HIDE = ("pawl_front", "manual_lever", "hook", "tail_roller", "shackles", "hook_spring", "hook_spring_leg",
             "catch_spring", "catch_spring_leg", "switch_lever", "microswitch", "switch_screws")
STOP = p.HOOK_STOP
RIM_ROT = p.PAWL_RELEASE_ROT - 0.4  # tip resting on the rim (the tip is trimmed to clear the rim at the release angle)
S0 = lm.shackle_seat(0.0)   # core coordinates, like every pose here; render shows them hanging


def _off(pt, d):
    """pt (core) moved by d given in hang coordinates (right, up as it hangs)."""
    v = p.vec_to_core(d)
    return (pt[0] + v[0], pt[1] + v[1])


FAR = _off(lm.shackle_seat(STOP), (24, -28))  # where the shackles start and end: below and right of the open jaw


def pawl_on_rim(c):
    return RIM_ROT * min(1.0, c / 1.0)


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def path(pts, t):
    """Piecewise-linear path through pts, t in 0..1 (equal time per leg)."""
    n = len(pts) - 1
    k = min(int(t * n), n - 1)
    return lerp(pts[k], pts[k + 1], t * n - k)


T0, T1 = 0.3, 0.8   # slide starts once the floor tips past ~6 deg; off the end by T1


def fall_path(t):
    """Shackles during release: ride the jaw while it starts to swing, slide
    down the tipped floor and off its end, then drop."""
    L = lm.slide_off()
    if t <= T1:
        u = max(0.0, (t - T0) / (T1 - T0))
        return lm.shackle_on_floor(STOP * t, L * u * u)
    a = lm.shackle_on_floor(STOP * T1, L)
    return lerp(a, FAR, (t - T1) / (1 - T1))


def attach_path(t):
    """Shackles offered from below right, then sideways into the jaw's mouth."""
    s = lm.shackle_seat(STOP)
    return path([FAR, _off(s, (17, -2)), s], t)


HOME = -0.6  # unloaded, the pawl spring pushes the pawl this far past its loaded seat (the sear clicks over)


def timeline():
    frames = []

    def seg(n, caption, step, fn, hold=False):
        for i in range(n):
            t = 1.0 if hold else (i + 1) / n
            st = fn(ease(t))
            st.update(caption=caption, step=step)
            frames.append(st)

    rel = p.PAWL_RELEASE_ROT
    trip = p.sear_trip_rot()
    rim = pawl_on_rim(p.catch_for_hook(STOP))
    base = dict(plunger=0.0, coil=False, lever=0.0)
    st = lambda **k: {**base, **k}
    open_ = lambda t: st(phi=STOP, pawl=rim, sear=lm.sear_rest(rim), sh=FAR)
    approach = lambda t: st(phi=STOP, pawl=rim, sear=lm.sear_rest(rim), sh=attach_path(t))

    def close(t):
        phi = STOP * (1 - t)
        pw = pawl_on_rim(p.catch_for_hook(phi)) if t < 0.97 else HOME
        return st(phi=phi, pawl=pw, sear=lm.sear_rest(pw), sh=lm.shackle_seat(phi))

    latched = lambda t: st(phi=0.0, pawl=0.0, sear=0.0, sh=S0)

    # FIRE: the plunger travels to its stop; the sear trips at sear_trip_travel(),
    # then the load opens the pawl and the tail pushes the sear the rest of the way
    t_trip = p.sear_trip_travel() / p.SOL_STOP * 0.5

    def fire(t):
        lift = p.SOL_STOP * min(1.0, t / 0.5)
        pw = rel * max(0.0, (t - t_trip) / (1 - t_trip)) ** 1.5
        sr = max(lm.sear_from_plunger(lift), lm.sear_rest(pw) if pw > 0 else 0.0)
        return st(phi=0.0, pawl=pw, sear=sr, plunger=lift, coil=True, sh=S0)

    fall = lambda t: st(phi=STOP * t, pawl=rel, sear=lm.sear_rest(rel), plunger=p.SOL_STOP, coil=True, sh=fall_path(t))

    def settle(t):
        pw = rel + (rim - rel) * t
        return st(phi=STOP, pawl=pw, sear=lm.sear_rest(pw), plunger=p.SOL_STOP * (1 - t), sh=FAR)

    # manual release: the lever pulls MAN_TRAVEL; the sear trips at lever_trip_travel()
    lam_trip = lm.lever_trip_travel()
    l_trip = lam_trip / p.MAN_TRAVEL * 0.5

    def pull(t):
        lam = p.MAN_TRAVEL * min(1.0, t / 0.5)
        pw = rel * max(0.0, (t - l_trip) / (1 - l_trip)) ** 1.5
        sr = max(lm.sear_from_lever(lam), lm.sear_rest(pw) if pw > 0 else 0.0)
        return st(phi=0.0, pawl=pw, sear=sr, lever=lam, sh=S0, show_lever=True)

    mfall = lambda t: st(phi=STOP * t, pawl=rel, sear=max(lm.sear_rest(rel), lm.sear_from_lever(p.MAN_TRAVEL)),
                         lever=p.MAN_TRAVEL, sh=fall_path(t), show_lever=True)

    def mlet(t):
        pw = rel + (rim - rel) * t
        lam = p.MAN_TRAVEL * (1 - t)
        return st(phi=STOP, pawl=pw, sear=max(lm.sear_rest(pw), lm.sear_from_lever(lam)), lever=lam, sh=FAR, show_lever=True)

    for att, rls in [("1  Attach", "2  Release (radio)"), ("3  Reattach", "4  Release (manual lever)")]:
        seg(7, "Open: the hook spring holds the jaw open", att, open_, hold=True)
        seg(12, "Offer the shackles into the open jaw", att, approach)
        seg(18, "Push up: the hook shuts, the pawl drops in, the sear clicks over", att, close)
        seg(16, "Latched: the sear holds the pawl, the pawl holds the catch", att, latched, hold=True)
        if rls.startswith("2"):
            seg(12, "FIRE: the plunger lifts the sear; the load opens the pawl", rls, fire)
            seg(18, "The hook swings open, the floor tips and the shackles slide off", rls, fall)
            seg(7, "Pulse ends: pawl and sear rest on the rim, ready to reattach", rls, settle)
        else:
            seg(14, "Pull the lever tab sideways: its pin lifts the sear; the load opens the pawl", rls, pull)
            seg(18, "The hook swings open, the floor tips and the shackles slide off", rls, mfall)
            seg(7, "Let go: the sear spring pushes the lever home", rls, mlet)
    return frames


def meshes():
    """Tessellate each part once in its latched pose."""
    out = []
    import cadquery as cq
    moving = {"pawl_spring": [p.PSPRING_TURNS, p.PSPRING_TURNS + 1], "hook_spring": [p.HSPRING_TURNS, p.HSPRING_TURNS + 1],
              "catch_spring": [p.CSPRING_TURNS, p.CSPRING_TURNS + 1], "sear_spring": [p.SSPRING_TURNS, p.SSPRING_TURNS + 1]}
    springs = lm.springs()
    for name, shape, rgb, alpha in lm.build("latched"):
        if name.startswith("webbing"):
            continue  # webbing runs end on in this view
        if name == "manual_lever":
            alpha = 0.28  # outside the (hidden) cover: see-through so the pawl and sear show
        if name in moving:
            sol = springs[name]
            fixed = cq.Compound.makeCompound([s for k, s in enumerate(sol) if k not in moving[name]])
            mov = cq.Compound.makeCompound([s for k, s in enumerate(sol) if k in moving[name]])
            out.append((name, rd.tessellate(fixed), rgb, alpha))
            out.append((name + "_leg", rd.tessellate(mov), rgb, alpha))
            continue
        out.append((name, rd.tessellate(shape), rgb, alpha))
    return out


def rotz(v, deg, c=(0.0, 0.0)):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    x, y = v[:, 0] - c[0], v[:, 1] - c[1]
    w = v.copy()
    w[:, 0] = c[0] + ca * x - sa * y
    w[:, 1] = c[1] + sa * x + ca * y
    return w


def pose(base, s):
    P = p.pawl_pivot()
    c = p.catch_for_hook(s["phi"])
    parts = []
    for name, (v, t), rgb, alpha in base:
        if name == "catch":
            v = rotz(v, c)
        elif name in ("pawl", "pawl_front", "coupling_dowel", "pawl_spring_leg"):
            v = rotz(v, s["pawl"], P)
        elif name in ("sear", "sear_roller", "sear_roller_pin", "sear_roller_spacer", "sear_dowel", "sear_spring_leg"):
            v = rotz(v, -s["sear"], p.SEAR_S)
        elif name in ("manual_lever", "trip_pin"):
            v = rotz(v, s["lever"], P)
        elif name == "catch_spring_leg":
            v = rotz(v, c)
        elif name == "plunger":
            v = v + np.array([0, s["plunger"], 0])
        elif name in ("hook", "tail_roller", "hook_spring_leg"):
            v = rotz(v, -s["phi"], p.HOOK_PIVOT)
        elif name == "shackles":
            v = v + np.array([s["sh"][0] - S0[0], s["sh"][1] - S0[1], 0])
        elif name == "solenoid_coil" and s["coil"]:
            rgb = (0.95, 0.25, 0.2)
        parts.append((name, (v, t), rgb, alpha))
    return parts, c


_BASE = None


def _init():
    global _BASE
    _BASE = meshes()


def frame_image(args):
    i, s = args
    parts, c = pose(_BASE, s)
    main_parts = [q for q in parts if q[0] != "manual_lever" or s.get("show_lever")]
    far_h = p.to_hang(FAR)
    frame = np.array([[-60, 60, 0], [28, far_h[1] - 9, 25]])   # hang coordinates
    im = Image.new("RGB", SIZE, (247, 247, 245))
    im.paste(rd.render(main_parts, None, view=(0, 0), size=MAIN, title=None, frame_hang=frame), (0, 0))
    # close-up of the sear, pawl tail and plunger, with the front pawl hidden
    zf = np.array([[p.SEAR_ARM_X0 - 4.5, p.SEAR_NUB_Y - 2.6, 0], [p.SEAR_S[0] + 7.5, p.tail_corner()[1] + 6.5, 25]])
    zparts = [(n, m, rgb, 0.45 if n == "sear" else a) for n, m, rgb, a in parts if n not in ZOOM_HIDE]  # see the roller on the ledge
    zoom = rd.render(zparts, None, view=(0, 0), size=ZOOM, frame=zf)
    zx, zy = MAIN[0] - 10, 150
    im.paste(zoom, (zx, zy))
    d = ImageDraw.Draw(im)
    d.rectangle([zx, zy, zx + ZOOM[0] - 1, zy + ZOOM[1] - 1], outline=(190, 190, 190))
    d.text((zx + 4, zy - 32), "Close-up: sear see-through, front pawl hidden", fill=(70, 70, 70),
           font=ImageFont.truetype("DejaVuSans.ttf", 19))
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    font = ImageFont.truetype("DejaVuSans.ttf", 23)
    small = ImageFont.truetype("DejaVuSans.ttf", 21)
    d.text((28, 20), s["step"], fill=(25, 25, 25), font=big)
    d.text((28, 66), s["caption"], fill=(45, 45, 45), font=font)
    # status panel, bottom right
    latched = s["phi"] < 0.5 and s["pawl"] < 1.0 and s["sear"] < p.sear_trip_rot()
    grey = (150, 150, 150)
    rows = [
        ("Solenoid", "PULSE" if s["coil"] else "off", (230, 60, 50) if s["coil"] else grey),
        ("Sear", "set" if s["sear"] < p.sear_trip_rot() else "tripped", (0, 170, 130) if s["sear"] < p.sear_trip_rot() else grey),
        ("Latch switch", "LATCHED" if c < 2.0 else "open", (0, 170, 130) if c < 2.0 else grey),
        ("Holds load", "yes" if latched else "no", (0, 170, 130) if latched else grey),
    ]
    x0, y0 = SIZE[0] - 330, SIZE[1] - 230
    d.rounded_rectangle([x0 - 16, y0 - 14, SIZE[0] - 24, y0 + 4 * 34 + 2], 10, fill=(255, 255, 255), outline=(190, 190, 190))
    for k, (lab, val, col) in enumerate(rows):
        y = y0 + 34 * k
        d.text((x0, y), lab, fill=(60, 60, 60), font=small)
        d.ellipse([x0 + 165, y + 5, x0 + 179, y + 19], fill=col)
        d.text((x0 + 188, y), val, fill=(30, 30, 30), font=small)
    d.text((28, SIZE[1] - 40), "Front view, cover off. Hook jaw on the soft shackles of a highline joint", fill=(110, 110, 110), font=small)
    return i, im


def main():
    frames = timeline()
    os.makedirs(rd.RENDERS, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2)), initializer=_init) as pool:
        ims = dict(pool.imap_unordered(frame_image, list(enumerate(frames))))
    seq = [ims[i] for i in range(len(frames))]
    # 15 fps; hold the latched and open frames a little by repeating is already
    # in the timeline
    pal = [im.convert("P", palette=Image.ADAPTIVE, colors=128) for im in seq]
    pal[0].save(OUT_GIF, save_all=True, append_images=pal[1:], duration=66, loop=0, optimize=True)
    print("wrote", OUT_GIF, len(seq), "frames")
    if shutil.which("ffmpeg"):
        tmp = os.path.join(HERE, "out", "_frames")
        os.makedirs(tmp, exist_ok=True)
        for i, im in enumerate(seq):
            im.save(os.path.join(tmp, f"f{i:04d}.png"))
        mp4 = os.path.join(rd.RENDERS, "latch_cycle.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "15", "-i", os.path.join(tmp, "f%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=True)
        shutil.rmtree(tmp)
        print("wrote", mp4)


if __name__ == "__main__":
    if len(sys.argv) > 1:  # preview single frames: python3 anim.py 30 70
        _init()
        fr = timeline()
        for i in map(int, sys.argv[1:]):
            frame_image((i, fr[i]))[1].save(f"/tmp/anim_{i}.png")
    else:
        main()
