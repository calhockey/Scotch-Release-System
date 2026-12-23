"""Read the receiver .kicad_pcb and write board_envelope.json for the box model:
the board's outline and holes, and every fitted part's courtyard with a height,
in the latch's core coordinates (x = 136 - x_kicad, y = 124.5 - y_kicad).

    python3 board_envelope.py ../../hardware/Receiver/Receiver.kicad_pcb
"""

import json
import math
import os
import re
import sys

X0, Y0 = 136.0, 124.5
# height above the board (mm). JST: with the plug in, usual figure, measure a real one
HEIGHT = {"U1": 3.2, "U2": 3.0, "J2": 3.26, "J3": 8.0, "J5": 8.0, "J6": 8.0, "C19": 10.2, "D2": 2.4, "D6": 2.4,
          "L1": 1.2, "L2": 1.5, "D3": 0.8, "D4": 0.8}
SKIP = ("H", "TP", "J4", "SW", "JP")   # not fitted, or flat


def core(x, y):
    return round(X0 - x, 3), round(Y0 - y, 3)


def main(path):
    s = open(path).read()
    outline = []
    for kind, body in re.findall(r"\n\t\(gr_(line|arc|circle)(.*?)\n\t\)", s, re.S):
        if '"Edge.Cuts"' in body:
            outline.append([kind] + [core(float(a), float(b)) for a, b in
                                     re.findall(r"\((?:start|mid|end|center) ([-\d.]+) ([-\d.]+)\)", body)])
    parts = []
    for f in re.split(r"\n\t\(footprint ", s)[1:]:
        ref = re.search(r'"Reference" "([^"]+)"', f)[1]
        if ref.startswith(SKIP):
            continue
        at = [float(v) for v in re.search(r"\n\t\t\(at ([^)]*)\)", f)[1].split()]
        a = math.radians(-at[2]) if len(at) > 2 else 0.0
        if ref == "U1":                      # the module (18 x 25.5 mm); its courtyard has the antenna keep-out
            pts = [(-9, -12.75), (9, 12.75)]
        else:
            pts = []
            for g in re.split(r"\n\t\t\(", f)[1:]:
                if g.startswith("fp_") and ".CrtYd" in g:
                    pts += [(float(x), float(y)) for x, y in re.findall(r"\((?:start|end|xy|center|mid) ([-\d.]+) ([-\d.]+)\)", g)]
        if not pts:
            continue                         # no courtyard: nothing standing on the board
        q = [core(at[0] + x * math.cos(a) - y * math.sin(a), at[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
        xs, ys = [v[0] for v in q], [v[1] for v in q]
        parts.append({"ref": ref, "box": [min(xs), min(ys), max(xs), max(ys)], "h": HEIGHT.get(ref, 1.2)})
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "board_envelope.json")
    json.dump({"source": os.path.basename(path), "outline": outline, "parts": parts}, open(out, "w"), indent=1)
    print(len(parts), "parts,", len(outline), "outline pieces ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
