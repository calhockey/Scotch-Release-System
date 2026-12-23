"""Editable STEP export of the receiver (latched pose).

Writes to out/step/:
  scotch_receiver_assembly.step   whole receiver as a nested assembly. Every
                                  part is its own named, coloured solid body,
                                  grouped as housing / latch / fasteners /
                                  electronics / highline. Opens in Fusion,
                                  SolidWorks, Onshape, FreeCAD as components.
  parts/<name>.step               each part you make (printed or cut) on its
                                  own, in assembly coordinates, so a part
                                  edited in CAD drops straight back in place.

Coordinates (mm), as the box hangs: +X right, +Y up (the tab is at the top,
the highline hangs below), +Z out of the front cover. The hook pivot is at
(-21, 0) and the catch pivot 21 mm straight above it, at (-21, 21). (The
Python model works in "core" coordinates, the same turned 90 deg clockwise
about the hook pivot, with the catch pivot at the origin; see params.py.)
The STEP is B-rep: solids with no feature history. For history, edit
params.py and run this script again (python3 step_export.py).
"""

import os

import cadquery as cq

import electronics as el
import housing as hs
import latch_model as lm
import params as p

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "step")

ASA_DARK = (0.24, 0.27, 0.32)
ASA_LIGHT = (0.93, 0.93, 0.9)
STEEL = (0.62, 0.64, 0.68)
BRASS = (0.8, 0.6, 0.25)


def _solid(s):
    return s.val() if hasattr(s, "val") else s


def latch_parts():
    """Latch parts in the latched pose. The catch is split into the parts
    you actually make: two plates, hub sleeve and spacer sleeve."""
    built = {n: (s, c) for n, s, c, a in lm.build("latched")}
    c_rot = p.catch_for_hook(0.0)
    rear, front, hub, spacer = lm.catch_plates()
    gap0 = p.Z_CATCH + p.CATCH_PLATE_T
    gap1 = p.Z_COVER - p.GAP - p.CATCH_PLATE_T
    place = lambda w, z, xy=(0, 0): lm.rot_z(w.translate((xy[0], xy[1], z)), c_rot)
    orange = built["catch"][1]
    out = [
        ("hook", built["hook"]),
        ("hook_tail_roller", built["tail_roller"]),
        ("catch_plate_rear", (place(rear, p.Z_CATCH), orange)),
        ("catch_plate_front", (place(front, gap1), orange)),
        ("catch_hub_sleeve", (place(hub, gap0 + 0.1), orange)),
        ("catch_spacer_sleeve", (place(spacer, gap0 + 0.1, lm.SPACER_XY), orange)),
        ("pawl", built["pawl"]),
        ("pawl_front", built["pawl_front"]),
        ("solenoid_adafruit412_frame", built["solenoid_frame"]),
        ("solenoid_adafruit412_coil", built["solenoid_coil"]),
        ("solenoid_adafruit412_armature_and_cap", built["plunger"]),
        ("solenoid_stroke_clip", built["sol_spacer"]),
        ("microswitch", built["microswitch"]),
        ("microswitch_lever", built["switch_lever"]),
        ("microswitch_screws_M2x10", built["switch_screws"]),
    ]
    out += [("pawl_coupling_dowel_3x18.5", built["coupling_dowel"]),
            ("sear", built["sear"]), ("sear_roller_bearing_681X_1.5x4x2", built["sear_roller"]), ("sear_roller_pin_1.5x6", built["sear_roller_pin"]),
            ("sear_roller_spacer_2x1.5x1.3", built["sear_roller_spacer"]),
            ("sear_dowel_2x11", built["sear_dowel"]),
            ("manual_release_lever", built["manual_lever"]), ("manual_trip_pin_3x11", built["trip_pin"])]
    out += [(n, built[n]) for n in ("pawl_spring", "hook_spring", "catch_spring", "sear_spring")]
    return [(n, _solid(s), c) for n, (s, c) in out]


def fasteners():
    by_x = {0.0: "pin_catch_4x36", p.pawl_pivot()[0]: "pin_pawl_3x28_eclip", p.HOOK_PIVOT[0]: "pin_hook_4x30", p.SEAR_S[0]: "pin_sear_3x26"}
    out = [(by_x[min(by_x, key=lambda k: abs(k - s.Center().x))], s, STEEL) for s in hs.pins().val().Solids()]
    mx, my = hs.manual_magnet_xy()
    z = hs.ZF + p.COVER_T - p.MAN_POCKET_D - p.MAN_MAG_T
    out.append(("magnet_5x1_lever_detent", cq.Workplane("XY").workplane(offset=z).center(mx, my).circle(p.MAN_MAG_D / 2).extrude(p.MAN_MAG_T).val(), (0.5, 0.5, 0.55)))
    for i, s in enumerate(sorted(hs.inserts().val().Solids(), key=lambda s: (round(s.Center().z), s.Center().x, s.Center().y))):
        out.append((f"insert_m3_{i + 1}", s, BRASS))
    return out


def groups():
    """Every part, turned to hang (see the coordinates above)."""
    g = _groups()
    return {k: [(n, lm.to_hang(s), c) for n, s, c in v] for k, v in g.items()}


def _groups():
    return {
        "housing": [("tub", hs.tub().val(), ASA_DARK), ("front_cover", hs.front_cover().val(), ASA_LIGHT),
                    ("back_lid", hs.back_lid().val(), ASA_DARK),
                    ("antenna_cap", hs.antenna_cap().val(), ASA_LIGHT)],
        "latch": latch_parts(),
        "fasteners": fasteners(),
        "electronics": [(n, s.val(), c) for n, s, c in el.parts()],
        "highline_reference": [(n, _solid(s), c) for n, s, c, a in lm.build("latched") if n in ("shackles", "webbing_a", "webbing_b")],
    }


# Parts you make. Everything else is bought (or is reference geometry).
MADE = ["tub", "front_cover", "back_lid", "antenna_cap", "hook", "hook_tail_roller", "catch_plate_rear", "catch_plate_front",
        "catch_hub_sleeve", "catch_spacer_sleeve", "pawl", "pawl_front", "sear", "manual_release_lever",
        "solenoid_stroke_clip"]


def main():
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    top = cq.Assembly(name="scotch_receiver")
    for g, parts in groups().items():
        sub = cq.Assembly(name=g)
        for name, shape, rgb in parts:
            assert shape.isValid(), name
            sub.add(shape, name=name, color=cq.Color(*rgb, 1.0))
            if name in MADE:
                cq.exporters.export(cq.Workplane().add(shape), os.path.join(OUT, "parts", f"{name}.step"))
            print(f"{g:20s} {name}")
        top.add(sub, name=g)
    path = os.path.join(OUT, "scotch_receiver_assembly.step")
    top.save(path)
    print("wrote", path)


if __name__ == "__main__":
    main()
