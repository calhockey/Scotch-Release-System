"""Export the transmitter housing.

out/transmitter_housing_assembly.step  whole remote as a nested assembly:
    housing (shell, lid, window, gasket, USB bung, optional sun cover),
    fasteners (inserts, screws), electronics (PCB + parts, battery, e-paper,
    switches, SMA + whip, light pipe). Each part is its own named solid.
out/parts/<name>.step  each part you make, in assembly coordinates.
out/stl/<name>.stl     print files, already oriented for printing.
out/window_pc_1.5mm.dxf  laser-cut outline for the polycarbonate window.

    python3 export.py
"""

import os

import cadquery as cq

import electronics as el
import housing as hs
import params as p

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

ASA = (0.93, 0.92, 0.86)      # light colour keeps the e-paper under 50 C in sun
ASA_LID = (0.35, 0.38, 0.42)
PC = (0.75, 0.85, 0.95)
TPU = (0.15, 0.15, 0.15)
BRASS = (0.8, 0.6, 0.25)
STEEL = (0.62, 0.64, 0.68)


def made_parts():
    return [
        ("shell", hs.shell(), ASA),
        ("lid", hs.lid(), ASA_LID),
        ("window_pc", hs.window(), PC),
        ("window_vhb_tape", hs.window_tape(), (0.9, 0.9, 0.9)),
        ("screen_frame", hs.screen_frame(), (0.15, 0.15, 0.17)),
        ("gasket_cord", hs.gasket(), TPU),
        ("usb_bung_tpu", hs.usb_bung(), TPU),
        ("sun_cover_optional", hs.sun_cover(), ASA),
    ]


def _v(s):
    return s.val() if hasattr(s, "val") else s


def assembly():
    a = cq.Assembly(name="transmitter")
    h = cq.Assembly(name="housing")
    for n, s, c in made_parts():
        h.add(_v(s), name=n, color=cq.Color(*c))
    f = cq.Assembly(name="fasteners")
    f.add(_v(hs.inserts()), name="m3_heat_set_inserts", color=cq.Color(*BRASS))
    f.add(_v(hs.screws()), name="m3_csk_screws", color=cq.Color(*STEEL))
    e = cq.Assembly(name="electronics")
    for n, s, c in el.parts():
        e.add(_v(s), name=n, color=cq.Color(*c))
    a.add(h)
    a.add(f)
    a.add(e)
    return a


# print orientation: rotate so the listed face is on the bed (z = 0)
PRINT = {
    "shell": ((1, 0, 0), 180),          # front face down
    "lid": (None, 0),                   # outer face down already
    "screen_frame": ((1, 0, 0), 180),   # sleeve top on the bed, pocket up
    "usb_bung_tpu": ((0, 1, 0), 90),
    "sun_cover_optional": ((1, 0, 0), 180),
}


def main():
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)
    assembly().save(os.path.join(OUT, "transmitter_housing_assembly.step"))
    print("wrote assembly")
    for n, s, c in made_parts():
        v = _v(s)
        cq.exporters.export(v, os.path.join(OUT, "parts", n + ".step"))
        if n in PRINT:
            axis, ang = PRINT[n]
            w = cq.Workplane().add(v)
            if axis:
                w = w.rotate((0, 0, 0), axis, ang)
            bb = _v(w).BoundingBox()
            w = w.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
            cq.exporters.export(_v(w), os.path.join(OUT, "stl", n + ".stl"), tolerance=0.02, angularTolerance=0.15)
    # window DXF (outline only, 1.5 mm PC)
    wx, wy = hs.win_centre()
    sk = cq.Workplane("XY").rect(p.WIN_W, p.WIN_H).extrude(1).edges("|Z").fillet(1.0)
    cq.exporters.export(sk.faces("<Z"), os.path.join(OUT, "window_pc_1.5mm.dxf"))
    print("done")


if __name__ == "__main__":
    main()
