"""Read the transmitter .kicad_pcb and write pcb_envelope.json: every footprint's
courtyard box (board coordinates) and an assumed height, for the housing
model's clearance checks and renders.

Board coordinates: origin at the board centre, +X right, +Y toward the
antenna (top) edge, +Z out of the component side. KiCad (xk, yk) maps to
(xk - 126, 142 - yk) for the 52 x 84 board at (100, 100).

    python3 pcb_envelope.py ../../hardware/Scotch/Scotch.kicad_pcb
"""

import json
import math
import os
import re
import sys

X0, Y0 = 126.0, 142.0

# Height above the board top (mm), mated plug included for the JSTs.
HEIGHT = {
    "U1": 3.2, "U2": 3.0, "J1": 2.0, "J2": 3.3, "J3": 10.5, "J5": 10.5,
    "J6": 8.0, "J4": 8.5, "SW1": 2.0, "SW2": 2.0, "D2": 2.4, "L1": 1.2,
    "L2": 1.6,
}


def height(ref):
    if ref in HEIGHT:
        return HEIGHT[ref]
    if ref.startswith("TP"):
        return 0.6
    return 1.2


def blocks(s, key):
    out, i = [], 0
    while True:
        i = s.find("(" + key + " ", i)
        if i < 0:
            return out
        d = 0
        for j in range(i, len(s)):
            if s[j] == "(":
                d += 1
            elif s[j] == ")":
                d -= 1
                if d == 0:
                    break
        out.append(s[i:j + 1])
        i = j + 1


def main(path):
    s = open(path).read()
    parts = []
    for f in blocks(s, "footprint"):
        ref = re.search(r'\(property "Reference" "([^"]+)"', f).group(1)
        m = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", f)
        fx, fy, fr = float(m.group(1)), float(m.group(2)), float(m.group(3) or 0)
        a = math.radians(-fr)

        def tr(x, y):
            return (fx + x * math.cos(a) - y * math.sin(a),
                    fy + x * math.sin(a) + y * math.cos(a))

        xs, ys = [], []
        for l in re.finditer(r'\(fp_(?:line|rect|circle|poly|arc)(.*?)\(layer "F\.CrtYd"\)', f, re.S):
            for q in re.finditer(r"\((?:start|end|xy|center|mid) ([-\d.]+) ([-\d.]+)\)", l.group(1)):
                gx, gy = tr(float(q.group(1)), float(q.group(2)))
                xs.append(gx)
                ys.append(gy)
        if not xs:  # no courtyard: use the pads
            for p in blocks(f, "pad"):
                pm = re.search(r"\(at ([-\d.]+) ([-\d.]+)", p)
                sm = re.search(r"\(size ([-\d.]+) ([-\d.]+)", p)
                gx, gy = tr(float(pm.group(1)), float(pm.group(2)))
                r = max(float(sm.group(1)), float(sm.group(2))) / 2
                xs += [gx - r, gx + r]
                ys += [gy - r, gy + r]
        if ref == "U1":  # module body only, not the antenna keep-out
            xs, ys = [fx - 9, fx + 9], [100.0, 125.5]
        box = [min(xs) - X0, Y0 - max(ys), max(xs) - X0, Y0 - min(ys)]
        parts.append({"ref": ref, "box": [round(v, 2) for v in box],
                      "h": height(ref), "at": [round(fx - X0, 2), round(Y0 - fy, 2), fr]})
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcb_envelope.json")
    json.dump({"source": os.path.basename(path), "parts": parts}, open(out, "w"), indent=1)
    print(len(parts), "footprints ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
