"""Mesh pack for the browser viewer: viewer/model.json.

    python3 viewer_export.py
"""

import base64
import json
import os

import numpy as np

import electronics as el
import export as ex
import housing as hs

HERE = os.path.dirname(os.path.abspath(__file__))

# group -> explode offset along Z (mm, toward the back)
GROUPS = {"Shell": 0, "Window": 0, "Screen frame": -4, "E-paper": -8, "PCB": -16,
          "Controls": 0, "Antenna": 0, "Battery": -30, "Lid": -46, "Screws": -60,
          "Inserts": 0, "USB bung": 0, "Sun cover": 14}


def group(name):
    if name in ("pcb",) or name[:1] in "RCDLQUJT" and name not in ("light_pipe",):
        return "PCB"
    if name.startswith("epaper"):
        return "E-paper"
    if name.startswith(("fire", "arm", "power", "light_pipe")):
        return "Controls"
    if name.startswith(("sma", "antenna")):
        return "Antenna"
    if name.startswith("lipo"):
        return "Battery"
    return "PCB"


def collect():
    out = [("shell", hs.shell(), ex.ASA, "Shell"), ("lid", hs.lid(), ex.ASA_LID, "Lid"),
           ("gasket", hs.gasket(), ex.TPU, "Lid"),
           ("window", hs.window(), ex.PC, "Window"), ("screen_frame", hs.screen_frame(), (0.15, 0.15, 0.17), "Screen frame"),
           ("usb_bung", hs.usb_bung(), ex.TPU, "USB bung"), ("sun_cover", hs.sun_cover(), ex.ASA, "Sun cover"),
           ("inserts", hs.inserts(), ex.BRASS, "Inserts"), ("screws", hs.screws(), ex.STEEL, "Screws")]
    out += [(n, s, c, group(n)) for n, s, c in el.parts()]
    return out


def main():
    os.makedirs(os.path.join(HERE, "viewer"), exist_ok=True)
    blobs, meta, off = [], [], 0
    for name, shape, rgb, g in collect():
        sh = shape.val() if hasattr(shape, "val") else shape
        verts, tris = sh.tessellate(0.05, 0.25)
        v = np.array([[q.x, q.y, q.z] for q in verts], np.float32)
        t = np.array(tris, np.uint32).reshape(-1)
        meta.append(dict(name=name, group=g, color=[round(c, 3) for c in rgb], v=[off, len(v)], i=[off + v.nbytes, len(t)]))
        blobs += [v.tobytes(), t.tobytes()]
        off += v.nbytes + t.nbytes
    data = base64.b64encode(b"".join(blobs)).decode()
    size = [round(x, 1) for x in hs.outer_size()]
    json.dump(dict(parts=meta, groups=GROUPS, size=size, bin=data), open(os.path.join(HERE, "viewer", "model.json"), "w"))
    print(len(meta), "parts", off // 1024, "KB")


if __name__ == "__main__":
    main()
