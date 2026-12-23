"""Work out how JLCPCB's drawing of each part is turned compared with ours.

JLCPCB places a part by the rotation and centre in its own library, the one
EasyEDA uses, and those often differ from KiCad's. This fetches each part's
JLCPCB footprint, lines its pads up with the pads on our boards, and writes the
parts that need a correction to jlc-corrections.csv for order_files.py. The
downloads are kept in jlc-parts beside pads.json; delete that folder to refresh.

Run from the repo root (pads.json comes from inside KiCad 10's Python):
  python3 hardware/tools/jlcpcb/jlc_match.py pads pads.json hardware/Receiver/Receiver.kicad_pcb hardware/ReceiverServo/ReceiverServo.kicad_pcb hardware/Scotch/Scotch.kicad_pcb
  python3 hardware/tools/jlcpcb/jlc_match.py match pads.json hardware/tools/jlcpcb/jlc-corrections.csv
"""
import csv
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

API = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"
UNIT = 0.254        # EasyEDA draws in units of 10 mil
CLOSE = 0.6         # pads must line up this well, in mm
SHIFT = 0.2         # smaller centre differences come from pad shapes and are ignored
CATHODE, ANODE = {"K", "C", "-"}, {"A", "+"}


def turn(points, degrees):
    """Turn points anticlockwise as seen on screen, with y pointing down."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return [(n, x * c + y * s, y * c - x * s) for n, x, y in points]


def dump_pads(out, *pcbs):
    import pcbnew
    parts = {}
    for pcb in pcbs:
        for fp in pcbnew.LoadBoard(pcb).GetFootprints():
            if fp.IsDNP() or not fp.HasField("LCSC") or not fp.GetFieldText("LCSC"):
                continue
            at = fp.GetPosition()
            pads = [(p.GetNumber(), pcbnew.ToMM(p.GetPosition().x - at.x), pcbnew.ToMM(p.GetPosition().y - at.y)) for p in fp.Pads() if p.GetNumber()]
            part = {
                "ref": fp.GetReference(),
                "footprint": str(fp.GetFPID().GetLibItemName()),
                "pads": turn(pads, -fp.GetOrientationDegrees()),
            }
            known = parts.setdefault(fp.GetFieldText("LCSC"), part)
            if known["footprint"] != part["footprint"]:
                sys.exit(f"{part['ref']} in {pcb}: the same JLCPCB part has two different footprints")
    json.dump(parts, open(out, "w"))


def jlc_part(code, cache):
    file = cache / f"{code}.json"
    if not file.exists():
        time.sleep(2)  # the site refuses requests that come too fast
        request = urllib.request.Request(API.format(code), headers={"User-Agent": "jlc-match/1.0"})
        with urllib.request.urlopen(request, timeout=30) as r:
            file.write_bytes(r.read())
    return json.loads(file.read_text()).get("result")


def jlc_pads(part, code, polarised):
    package = part["packageDetail"]["dataStr"]
    ox, oy = float(package["head"]["x"]), float(package["head"]["y"])
    pads = []
    for shape in package["shape"]:
        f = shape.split("~")
        if f[0] == "PAD":
            pads.append((f[8], (float(f[2]) - ox) * UNIT, (float(f[3]) - oy) * UNIT))
    if polarised:
        # KiCad always numbers the cathode 1. JLCPCB's drawings don't, so go by the pin names.
        rename = {}
        for shape in part["dataStr"]["shape"]:
            if shape.startswith("P~"):
                f = shape.split("^^")
                name, number = f[3].split("~")[4], f[4].split("~")[4]
                if name in CATHODE | ANODE:
                    rename[number] = "1" if name in CATHODE else "2"
        if len(rename) != 2:
            sys.exit(f"{code}: can't tell the cathode from the anode, check by hand")
        pads = [(rename[n], x, y) for n, x, y in pads]
    return pads


def fit(ours, theirs):
    """The turn that lines their pads up with ours, and what is left over."""
    def single(pads):
        names = [n for n, _, _ in pads]
        return {n: (x, y) for n, x, y in pads if names.count(n) == 1}
    best = None
    a = single(ours)
    for rotation in (0, 90, 180, 270):
        b = single(turn(theirs, rotation))
        gaps = [(b[n][0] - a[n][0], b[n][1] - a[n][1]) for n in a if n in b]
        dx, dy = (sum(g[i] for g in gaps) / len(gaps) for i in (0, 1))
        error = math.sqrt(sum((x - dx) ** 2 + (y - dy) ** 2 for x, y in gaps) / len(gaps))
        if best is None or error < best[0]:
            best = (error, rotation, dx, dy)
    return best


def match(pads, out):
    rows = []
    cache = Path(pads).with_name("jlc-parts")
    cache.mkdir(exist_ok=True)
    for code, part in sorted(json.load(open(pads)).items(), key=lambda p: p[1]["ref"]):
        theirs = jlc_part(code, cache)
        if not theirs:
            print(f"{part['ref']} ({code}): JLCPCB has no drawing of this part, so check it in their preview")
            continue
        polarised = part["footprint"].startswith(("LED_", "D_"))
        error, rotation, dx, dy = fit(part["pads"], jlc_pads(theirs, code, polarised))
        if error > CLOSE:
            sys.exit(f"{part['ref']} ({code}): the pads don't line up, {error:.2f} mm out")
        right, down = (round(-d, 2) + 0.0 if math.hypot(dx, dy) >= SHIFT else 0.0 for d in (dx, dy))
        if rotation or right or down:
            rows.append([code, part["footprint"], rotation, right, down])
            print(part["ref"], *rows[-1])
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["LCSC", "Footprint", "Rotation", "Right", "Down"])
        w.writerows(rows)


if __name__ == "__main__":
    {"pads": dump_pads, "match": match}[sys.argv[1]](*sys.argv[2:])
