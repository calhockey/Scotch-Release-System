"""Looping animation of the latch: attach, release, reattach, release.

Each part is tessellated once and then moved rigidly per frame, so the
whole loop renders in a few minutes. Writes renders/latch_cycle.gif (and
.mp4 when ffmpeg is installed).

The poses are kinematic, not simulated:
- the slot in the catch is radial, so the catch angle follows the toggle
  as it slides along the entry channel (params.catch_open_rot);
- while the catch is turned away from latched, the pawl tip rides on the
  catch rim, lifted by the notch depth;
- on FIRE the plunger lifts the pawl tail by PAWL_RELEASE_ROT, the catch
  spring turns the catch open and the loop falls out of the mouth.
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
SIZE = (840, 960)
FAR = 24.0  # how far below the latched position the toggle starts and ends

BX, BY = p.bar_closed()
TH_CLOSED = math.atan2(BY, BX)
Y_OPEN = -math.sqrt(p.CATCH_R**2 - p.CHANNEL_X**2)
RIM_ROT = math.degrees(math.asin(p.NOTCH_DEPTH / p.PAWL_ARM)) + 0.3  # tip just on the rim


def catch_angle(drop):
    y = BY - drop
    if y <= Y_OPEN:
        return p.catch_open_rot()
    return math.degrees((math.atan2(y, BX) - TH_CLOSED + math.pi) % (2 * math.pi) - math.pi)


def pawl_on_rim(c):
    """Pawl rotation while the tip rides the rim; it drops into the notch
    over the last degree of catch travel."""
    return RIM_ROT * min(1.0, c / 1.0)


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


def timeline():
    """List of frame states: dict(drop, pawl, plunger, coil, caption, step)."""
    frames = []

    def seg(n, caption, step, fn, hold=False):
        for i in range(n):
            t = 1.0 if hold else (i + 1) / n
            s = fn(ease(t))
            s.update(caption=caption, step=step)
            frames.append(s)

    rel = p.PAWL_RELEASE_ROT
    lift = lambda a: p.PAWL_TAIL * math.sin(math.radians(a))

    def approach(t):
        d = FAR * (1 - t)
        c = catch_angle(d)
        return dict(drop=d, pawl=pawl_on_rim(c), plunger=0.0, coil=False)

    latched = lambda t: dict(drop=0.0, pawl=0.0, plunger=0.0, coil=False)

    def fire(t):
        a = rel * t
        return dict(drop=0.0, pawl=a, plunger=lift(a), coil=True)

    def fall(t):
        return dict(drop=FAR * t, pawl=rel, plunger=lift(rel), coil=True)

    def settle(t):
        return dict(drop=FAR, pawl=rel + (RIM_ROT - rel) * t, plunger=lift(rel) * (1 - t), coil=False)

    for k, (att, rel_step) in enumerate([("1  Attach", "2  Release"), ("3  Reattach", "4  Release")]):
        seg(8, "Open: catch spring holds the slot facing the mouth", att, lambda t: approach(0), hold=True)
        seg(26, "Push the toggle up the throat: it turns the catch", att, approach)
        seg(16, "Latched: toggle trapped where throat and slot cross", att, latched, hold=True)
        seg(7, "FIRE: solenoid pushes the pawl tail and lifts the tip", rel_step, fire)
        seg(16, "Catch spring and line load spin the catch open: loop drops out", rel_step, fall)
        seg(7, "Pulse ends: plunger drops, pawl rests on the catch rim", rel_step, settle)
    return frames


MOVING = {"catch", "pawl", "plunger", "tesa_toggle", "tesa_loop", "webbing"}


def meshes():
    """Tessellate each part once in its latched pose."""
    out = []
    for name, shape, rgb, alpha in lm.build("latched"):
        out.append((name, rd.tessellate(shape), rgb, alpha))
    # display only: a light floor in the throat slot so the fixed throat shows
    floor = lm.throat(p.BASE_T - p.THROAT_D).faces("<Z").wires().toPending().extrude(0.3)
    floor = floor.intersect(lm.base_plate().translate((0, 0, 0)).union(lm.throat(p.BASE_T - p.THROAT_D)).intersect(
        lm.cq.Workplane("XY").center(0, p.PLATE_Y[0] + 50).rect(200, 100).extrude(10)))
    out.insert(1, ("throat_floor", rd.tessellate(floor.val()), (0.62, 0.66, 0.74), 1.0))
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
    c = catch_angle(s["drop"])
    parts = []
    for name, (v, t), rgb, alpha in base:
        if name == "catch":
            v = rotz(v, c)
        elif name == "pawl":
            v = rotz(v, s["pawl"], P)
        elif name == "plunger":
            v = v + np.array([0, s["plunger"], 0])
        elif name in ("tesa_toggle", "tesa_loop", "webbing"):
            v = v + np.array([0, -s["drop"], 0])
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
    frame = np.array([[p.PLATE_X[0] - 4, p.PLATE_Y[1] + 6, 0], [p.PLATE_X[1] + 4, BY - p.LOOP_DROP - FAR - 6, 25]])
    im = rd.render(parts, None, view=(0, 0), size=SIZE, title=None, frame=frame)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    font = ImageFont.truetype("DejaVuSans.ttf", 23)
    small = ImageFont.truetype("DejaVuSans.ttf", 21)
    d.text((28, 20), s["step"], fill=(25, 25, 25), font=big)
    d.text((28, 66), s["caption"], fill=(45, 45, 45), font=font)
    # status panel, bottom right
    latched = c < 2.0 and s["pawl"] < 1.0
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
    d.text((28, SIZE[1] - 40), "Front view, cover off. Scotch latch, 12 mm TESA loop", fill=(110, 110, 110), font=small)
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
