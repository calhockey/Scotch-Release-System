"""Render the latch model to PNG with a small numpy z-buffer rasteriser
(no OpenGL needed, so it runs headless)."""

import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import latch_model as lm

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "renders")


def tessellate(shape, tol=0.08):
    verts, tris = shape.tessellate(tol, 0.3)
    v = np.array([[q.x, q.y, q.z] for q in verts], float)
    t = np.array(tris, int)
    return v, t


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


def render(parts, path, view=(0, 0), size=(1600, 1200), title=None, labels=None, frame=None):
    R = view_matrix(*view)
    meshes = []
    for name, shape, rgb, alpha in parts:
        v, t = tessellate(shape)
        if len(t) == 0:
            continue
        meshes.append((name, v @ R.T, t, np.array(rgb), alpha))
    allv = np.concatenate([m[1] for m in meshes]) if frame is None else frame @ R.T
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
            q = to_px((np.array([xyz]) @ R.T))[0]
            d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=(200, 30, 30))
            bb = d.textbbox((q[0] + 12, q[1] - 14), text, font=small)
            d.rectangle([bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3], fill=(255, 255, 255), outline=(120, 120, 120))
            d.text((q[0] + 12, q[1] - 14), text, fill=(20, 20, 20), font=small)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    print("wrote", path)


def main():
    import params as p

    E = p.notch_point()
    P = p.pawl_pivot()
    T = p.pawl_tail()
    bx, by = p.bar_closed()
    zc = p.Z_CATCH + p.CATCH_T
    labels = [
        ("rotary catch", (-9, 9, zc)),
        ("pawl", (P[0] + 8, P[1] + 3, zc)),
        ("solenoid (pull)", (T[0] + 7, T[1] + 22, p.BASE_T + 14)),
        ("latch switch", (-29, 30, p.BASE_T + 6.4)),
        ("5 mm steel bar", (bx, by, p.Z_LINK_IN + p.LINK_GAP + p.LINK_T)),
        ("12 mm spool", (bx + 6, by - p.STIRRUP_PITCH, p.Z_LINK_IN + p.LINK_GAP + p.LINK_T)),
        ("TESA loop, 20 mm", (bx + 7, by - p.STIRRUP_PITCH - 28, p.Z_LINK_IN + p.LINK_GAP)),
        ("main + backup webbing", (bx + 13, by - p.STIRRUP_PITCH - 55, p.Z_LINK_IN + p.LINK_GAP + 3)),
    ]
    latched = lm.build("latched")
    released = lm.build("released")
    frame = np.array([[p.PLATE_X[0] - 4, p.PLATE_Y[1] + 12, 0], [p.PLATE_X[1] + 44, by - p.STIRRUP_PITCH - 92, 25]])
    render(latched, os.path.join(RENDERS, "front_latched.png"), view=(0, 0), size=(1300, 1500),
           title="Latched, cover off. No power needed to hold", labels=labels, frame=frame)
    render(released, os.path.join(RENDERS, "front_released.png"), view=(0, 0), size=(1300, 1500),
           title="Released. Pawl lifted, catch spun open, loop dropped", frame=frame)
    render(lm.build("latched", with_cover=True), os.path.join(RENDERS, "iso_latched.png"),
           view=(-40, 22), title="Latched, cover translucent: box hangs from the dogbone, loop holds the webbing")
    render(lm.build("latched", with_tape=False), os.path.join(RENDERS, "iso_mechanism.png"),
           view=(-28, 30), title="Mechanism detail (cover off)")


if __name__ == "__main__":
    main()
