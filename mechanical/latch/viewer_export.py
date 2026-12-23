"""Export the whole Scotch (housing, latch, electronics, tape) as a compact
mesh pack for the browser viewer: viewer/model.json (meshes base64-packed).
Meshes and kinematics are in core coordinates; the viewer turns the whole
model by K.hang about the hook pivot so it hangs.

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
    "Housing": ["tub", "back_lid", "antenna_cap"],
    "Front cover": ["front_cover"],
    "Hook and catch": ["hook", "tail_roller", "catch", "pawl", "pawl_front", "coupling_dowel", "microswitch", "switch_lever", "switch_screws", "pins",
                       "pawl_spring", "pawl_spring_leg", "hook_spring", "hook_spring_leg", "catch_spring", "catch_spring_leg"],
    "Sear and solenoid": ["sear", "sear_roller", "sear_roller_pin", "sear_roller_spacer", "sear_dowel", "sear_spring", "sear_spring_leg",
                          "solenoid_frame", "solenoid_coil", "plunger"],
    "Manual release": ["manual_lever", "trip_pin", "lever_magnet"],
    "Electronics": ["receiver_pcb", "esp32_s3", "e22_radio", "usb_c", "plug_J3_solenoid_switch", "plug_J5_battery",
                    "plug_J6_power_switch", "cap_C19_1000uF", "board_small_parts", "board_screws_M2x5", "led_light_pipes", "lipo_1500mAh"],
    "Antenna": ["sma_bulkhead_CAB011", "sma_nut_washer", "antenna_TI.08.C.0111_915MHz"],
    "Shackles and webbing": ["shackles", "webbing_a", "webbing_b"],
    "Inserts": ["inserts"],
}


def collect():
    skip = ("base_plate", "bottom_wall", "cover_plate", "pivots")
    import cadquery as cq
    # springs split into the part that stays put (coil + fixed leg) and the leg
    # that rides on the moving part, so the viewer can turn the leg with it
    moving = {"pawl_spring": [p.PSPRING_TURNS, p.PSPRING_TURNS + 1], "hook_spring": [p.HSPRING_TURNS, p.HSPRING_TURNS + 1],
              "catch_spring": [p.CSPRING_TURNS, p.CSPRING_TURNS + 1], "sear_spring": [p.SSPRING_TURNS, p.SSPRING_TURNS + 1]}
    springs = lm.springs()
    parts = []
    for n, s, c, a in lm.build("latched"):
        if n in skip:
            continue
        if n in moving:
            sol = springs[n]
            parts.append((n, cq.Compound.makeCompound([x for k, x in enumerate(sol) if k not in moving[n]]), c))
            parts.append((n + "_leg", cq.Compound.makeCompound([x for k, x in enumerate(sol) if k in moving[n]]), c))
            continue
        parts.append((n, s, c))
    mx, my = hs.manual_magnet_xy()
    z = hs.ZF + p.COVER_T - p.MAN_POCKET_D - p.MAN_MAG_T
    parts.append(("lever_magnet", cq.Workplane("XY").workplane(offset=z).center(mx, my).circle(p.MAN_MAG_D / 2).extrude(p.MAN_MAG_T).val(), (0.5, 0.5, 0.55)))

    parts += [(n, s.val(), c) for n, s, c in el.parts()]
    parts += [("pins", hs.pins().val(), (0.62, 0.64, 0.68)), ("inserts", hs.inserts().val(), (0.8, 0.6, 0.25))]
    asa_light = (0.93, 0.93, 0.9)
    parts += [("tub", hs.tub().val(), (0.24, 0.27, 0.32)), ("front_cover", hs.front_cover().val(), asa_light),
              ("back_lid", hs.back_lid().val(), (0.24, 0.27, 0.32)), ("antenna_cap", hs.antenna_cap().val(), asa_light)]
    return parts


def main():
    os.makedirs(OUT, exist_ok=True)
    group_of = {n: g for g, ns in GROUPS.items() for n in ns}
    blobs, meta, off = [], [], 0
    for name, shape, rgb in collect():
        verts, tris = shape.tessellate(0.04, 0.2)
        v = np.array([[q.x, q.y, q.z] for q in verts], np.float32)
        t = np.array(tris, np.uint32).reshape(-1)
        meta.append(dict(name=name, group=group_of.get(name, "Hook and catch"), color=[round(c, 3) for c in rgb],
                         v=[off, len(v)], i=[off + v.nbytes, len(t)]))
        blobs += [v.tobytes(), t.tobytes()]
        off += v.nbytes + t.nbytes
        print(f"{name:22s} {len(t)//3:7d} tris")
    import base64
    data = base64.b64encode(b"".join(blobs)).decode()
    bx, by = p.bar_closed()
    kin = dict(bx=bx, by=by, hook=list(p.HOOK_PIVOT), stop=p.HOOK_STOP, exit=p.hook_exit(), rim_rot=anim.RIM_ROT,
               rel_rot=p.PAWL_RELEASE_ROT, man_travel=p.MAN_TRAVEL, pawl_tail=p.PAWL_TAIL, pawl_pivot=list(p.pawl_pivot()),
               sear=list(p.SEAR_S), sear_trip=p.sear_trip_rot(), sear_fire=p.sear_max_rot(),
               sol_stop=p.SOL_STOP, sol_pregap=p.SOL_PREGAP, sol_x=p.SOL_X, sear_trip_travel=p.sear_trip_travel(),
               plunger_curve=[[round(x, 3), round(p.sear_for_lift(x), 2)] for x in [k * p.SOL_STOP / 34 for k in range(35)]],
               hang=p.HANG,
               rest_curve=[[round(a, 2), round(lm.sear_rest(a), 2)] for a in [0.0, 0.02, 0.1, 0.25, 0.5] + [k * p.PAWL_RELEASE_ROT / 24 for k in range(1, 25)]],
               lever_curve=[[round(l, 2), round(lm.sear_from_lever(l), 2)] for l in [k * p.MAN_TRAVEL / 16 for k in range(17)]],
               seat=list(anim.S0), far=list(anim.FAR), rise=p.JAW_FLOOR_RISE - p.HANG,   # jaw floor direction, in core coordinates
               slide_off=lm.slide_off(), open_rot=p.catch_open_rot(), size=[round(x, 1) for x in hs.outer_size()])
    with open(os.path.join(OUT, "model.json"), "w") as f:
        json.dump(dict(parts=meta, kin=kin, bin=data), f)
    print("wrote", OUT, off // 1024, "KB")
    import cadquery as cq
    asm = cq.Assembly(name="scotch_full")
    for name, shape, rgb in collect():
        asm.add(lm.to_hang(shape), name=name, color=cq.Color(*rgb, 1.0))   # as it hangs
    step = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "scotch_full_assembly.step")
    asm.save(step)
    print("wrote", step)


if __name__ == "__main__":
    main()
