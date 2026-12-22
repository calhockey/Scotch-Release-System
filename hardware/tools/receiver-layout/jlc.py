"""Write JLCPCB's parts list and placement file for the receiver panel.

Run from the repo root after exporting from KiCad 10:
  kicad-cli sch export bom --exclude-dnp --fields "Reference,Value,Footprint,LCSC" --group-by "LCSC,Footprint" --ref-range-delimiter "" -o bom.csv hardware/Receiver/Receiver.kicad_sch
  kicad-cli pcb export pos --format csv --units mm --exclude-dnp --side front -o pos.csv hardware/Receiver/panel/Receiver-panel.kicad_pcb
  python3 hardware/tools/receiver-layout/jlc.py bom.csv pos.csv hardware/Receiver/jlcpcb

Every part on the panel gets its own name, as JLCPCB asks: C1 on the first
board is C1_2 on the second. Rotations and centres are changed to JLCPCB's
own, from jlc-corrections.csv (made by jlc_match.py).
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path


def main(bom, pos, out):
    parts = [r for r in csv.DictReader(open(bom)) if r["LCSC"]]
    fixes = {r["LCSC"]: r for r in csv.DictReader(open(Path(__file__).with_name("jlc-corrections.csv")))}
    code = {ref: r["LCSC"] for r in parts for ref in r["Reference"].split(",")}

    places = defaultdict(list)
    for r in csv.DictReader(open(pos)):
        places[r["Ref"]].append(r)
    boards = max(len(p) for p in places.values())
    wrong = sorted(ref for ref in code if len(places[ref]) != boards)
    if wrong:
        sys.exit(f"in the parts list but not placed on every board: {wrong}")

    def name(ref, board):
        return ref if board == 0 else f"{ref}_{board + 1}"

    out = Path(out)
    out.mkdir(exist_ok=True)
    with open(out / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
        for r in parts:
            refs = [name(ref, b) for b in range(boards) for ref in r["Reference"].split(",")]
            w.writerow([r["Value"], ",".join(refs), r["Footprint"].split(":")[-1], r["LCSC"]])
    with open(out / "cpl.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for b in range(boards):
            for ref in code:
                r = sorted(places[ref], key=lambda p: -float(p["PosY"]))[b]
                x, y, turned = float(r["PosX"]), float(r["PosY"]), float(r["Rot"])
                fix = fixes.get(code[ref])
                if fix:
                    a, right, down = math.radians(turned), float(fix["Right"]), float(fix["Down"])
                    x += right * math.cos(a) + down * math.sin(a)
                    y += right * math.sin(a) - down * math.cos(a)
                    turned += float(fix["Rotation"])
                w.writerow([name(ref, b), f"{x:.4f}mm", f"{y:.4f}mm", "Top", f"{turned % 360:g}"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
