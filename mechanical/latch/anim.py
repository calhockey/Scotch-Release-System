"""Looping animation of the hook release: attach, release, reattach, release.

Each part is tessellated once and then moved rigidly per frame, so the
whole loop renders in a minute or two. Writes renders/latch_cycle.gif (and
.mp4 when ffmpeg is installed).

The poses are kinematic, not simulated:
- the hook turns about its pivot; its tail roller sits in the catch's
  radial slot, so the catch angle follows the roller (params.catch_for_hook)
  until the roller leaves the catch;
- while the catch is turned away from latched, the pawl tip rides on the
  catch rim, lifted by the notch depth;
- on FIRE the plunger lifts the pawl tail, the line load turns the hook open
  and the shackles slide off the jaw.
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
SIZE = (900, 960)
STOP = p.HOOK_STOP
RIM_ROT = p.PAWL_RELEASE_ROT - 0.4  # tip resting on the rim (the tip is trimmed to clear the rim at the release angle)
S0 = lm.shackle_seat(0.0)
FAR = (lm.shackle_seat(STOP)[0] + 24, lm.shackle_seat(STOP)[1] - 28)  # where the shackles start and end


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
    return path([FAR, (s[0] + 17, s[1] - 2), s], t)


def timeline():
    frames = []

    def seg(n, caption, step, fn, hold=False):
        for i in range(n):
            t = 1.0 if hold else (i + 1) / n
            st = fn(ease(t))
            st.update(caption=caption, step=step)
            frames.append(st)

    rel = p.PAWL_RELEASE_ROT
    lift = lambda a: p.PAWL_TAIL * math.sin(math.radians(a))
    rim = pawl_on_rim(p.catch_for_hook(STOP))
    open_ = lambda t: dict(phi=STOP, pawl=rim, plunger=0.0, coil=False, sh=FAR)
    approach = lambda t: dict(phi=STOP, pawl=rim, plunger=0.0, coil=False, sh=attach_path(t))

    def close(t):
        phi = STOP * (1 - t)
        return dict(phi=phi, pawl=pawl_on_rim(p.catch_for_hook(phi)), plunger=0.0, coil=False, sh=lm.shackle_seat(phi))

    latched = lambda t: dict(phi=0.0, pawl=0.0, plunger=0.0, coil=False, sh=S0)
    fire = lambda t: dict(phi=0.0, pawl=rel * t, plunger=lift(rel * t), coil=True, sh=S0)
    fall = lambda t: dict(phi=STOP * t, pawl=rel, plunger=lift(rel), coil=True, sh=fall_path(t))
    settle = lambda t: dict(phi=STOP, pawl=rel + (rim - rel) * t, plunger=lift(rel) * (1 - t), coil=False, sh=FAR)

    for att, rls in [("1  Attach", "2  Release"), ("3  Reattach", "4  Release")]:
        seg(7, "Open: the hook spring holds the jaw open", att, open_, hold=True)
        seg(12, "Offer the shackles into the open jaw", att, approach)
        seg(18, "Push up: the shackles swing the hook shut", att, close)
        seg(16, "Latched: the catch holds the hook's tail. No power to hold", att, latched, hold=True)
        seg(7, "FIRE: solenoid pushes the pawl tail and lifts the tip", rls, fire)
        seg(18, "The hook swings open, the floor tips and the shackles slide off", rls, fall)
        seg(7, "Pulse ends: pawl rests on the catch rim, ready to reattach", rls, settle)
    return frames


def meshes():
    """Tessellate each part once in its latched pose."""
    out = []
    import cadquery as cq
    moving = {"pawl_spring": [p.PSPRING_TURNS, p.PSPRING_TURNS + 1], "hook_spring": [p.HSPRING_TURNS, p.HSPRING_TURNS + 1],
              "catch_spring": [p.CSPRING_TURNS, p.CSPRING_TURNS + 1]}
    springs = lm.springs()
    for name, shape, rgb, alpha in lm.build("latched"):
        if name.startswith("webbing") or name == "manual_lever":
            continue  # webbing runs end on in this view; the lever is outside the (hidden) cover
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
        elif name in ("pawl", "pawl_front", "drive_pin", "pawl_spring_leg"):
            v = rotz(v, s["pawl"], P)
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
    frame = np.array([[p.PLATE_X[0] - 16, p.PLATE_Y[1] + 6, 0], [p.PLATE_X[1] + 4, FAR[1] - 8, 25]])
    im = rd.render(parts, None, view=(0, 0), size=SIZE, title=None, frame=frame)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    font = ImageFont.truetype("DejaVuSans.ttf", 23)
    small = ImageFont.truetype("DejaVuSans.ttf", 21)
    d.text((28, 20), s["step"], fill=(25, 25, 25), font=big)
    d.text((28, 66), s["caption"], fill=(45, 45, 45), font=font)
    # status panel, bottom right
    latched = s["phi"] < 0.5 and s["pawl"] < 1.0
    rows = [
        ("Solenoid", "PULSE" if s["coil"] else "off", (230, 60, 50) if s["coil"] else (150, 150, 150)),
        ("Latch switch", "LATCHED" if c < 2.0 else "open", (0, 170, 130) if c < 2.0 else (150, 150, 150)),
        ("Holds load", "yes" if latched else "no", (0, 170, 130) if latched else (150, 150, 150)),
    ]
    x0, y0 = SIZE[0] - 320, SIZE[1] - 175
    d.rounded_rectangle([x0 - 16, y0 - 14, SIZE[0] - 24, y0 + 3 * 34 + 2], 10, fill=(255, 255, 255), outline=(190, 190, 190))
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
