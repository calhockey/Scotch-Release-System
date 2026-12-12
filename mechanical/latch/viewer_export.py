"""Export the whole Scotch (housing, latch, electronics, tape) as a compact
mesh pack for the browser viewer: viewer/model.json (meshes base64-packed).

python3 viewer_export.py [outdir]
"""

import json
import math
import os
import sys

import numpy as np

import anim
import electronics as el
import housing as hs
import latch_model as lm
import params as p

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer")

GROUPS = {
    "Housing": ["tub", "back_lid"],
    "Front cover": ["front_cover"],
    "Latch": ["catch", "pawl", "solenoid_frame", "solenoid_coil", "plunger", "microswitch", "switch_lever", "spring0", "spring1", "pins"],
    "Electronics": ["heltec_pcb", "heltec_module", "heltec_oled", "usb_c", "lipo_1500mAh", "helical_antenna_915", "cap_1000uF", "boost_driver_board"],
    "Tape and webbing": ["tesa_toggle", "tesa_loop", "webbing"],
    "Inserts": ["inserts"],
}


def collect():
    skip = ("base_plate", "bottom_wall", "cover_plate", "pivots")
    import cadquery as cq
    parts = [(n, s, c) for n, s, c, a in lm.build("latched") if n not in skip]
    # show a 70 mm length of webbing, not the full 100 mm
    trim = cq.Workplane("XY").workplane(offset=-22).rect(200, 200).extrude(70).val()
    parts = [(n, s.intersect(trim) if n == "webbing" else s, c) for n, s, c in parts]
    parts += [(n, s.val(), c) for n, s, c in el.parts()]
    parts += [("pins", hs.pins().val(), (0.62, 0.64, 0.68)), ("inserts", hs.inserts().val(), (0.8, 0.6, 0.25))]
    petg = (0.93, 0.93, 0.9)
    parts += [("tub", hs.tub().val(), (0.24, 0.27, 0.32)), ("front_cover", hs.front_cover().val(), petg),
              ("back_lid", hs.back_lid().val(), (0.24, 0.27, 0.32))]
    return parts


def main():
    os.makedirs(OUT, exist_ok=True)
    group_of = {n: g for g, ns in GROUPS.items() for n in ns}
    blobs, meta, off = [], [], 0
    for name, shape, rgb in collect():
        verts, tris = shape.tessellate(0.04, 0.2)
        v = np.array([[q.x, q.y, q.z] for q in verts], np.float32)
        t = np.array(tris, np.uint32).reshape(-1)
        meta.append(dict(name=name, group=group_of.get(name, "Latch"), color=[round(c, 3) for c in rgb],
                         v=[off, len(v)], i=[off + v.nbytes, len(t)]))
        blobs += [v.tobytes(), t.tobytes()]
        off += v.nbytes + t.nbytes
        print(f"{name:22s} {len(t)//3:7d} tris")
    import base64
    data = base64.b64encode(b"".join(blobs)).decode()
    kin = dict(bx=anim.BX, by=anim.BY, th_closed=anim.TH_CLOSED, y_open=anim.Y_OPEN, rim_rot=anim.RIM_ROT,
               rel_rot=p.PAWL_RELEASE_ROT, pawl_tail=p.PAWL_TAIL, pawl_pivot=list(p.pawl_pivot()), far=anim.FAR,
               open_rot=p.catch_open_rot(), size=[round(x, 1) for x in hs.outer_size()])
    with open(os.path.join(OUT, "model.json"), "w") as f:
        json.dump(dict(parts=meta, kin=kin, bin=data), f)
    print("wrote", OUT, off // 1024, "KB")
    import cadquery as cq
    asm = cq.Assembly(name="scotch_full")
    for name, shape, rgb in collect():
        asm.add(shape, name=name, color=cq.Color(*rgb, 1.0))
    step = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "scotch_full_assembly.step")
    asm.save(step)
    print("wrote", step)


if __name__ == "__main__":
    main()
