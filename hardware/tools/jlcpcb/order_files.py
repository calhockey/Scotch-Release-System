"""Make everything JLCPCB needs to build a panel of two boards.

Run inside KiCad 10's Python from the repo root:
  python3 hardware/tools/jlcpcb/order_files.py Receiver
  python3 hardware/tools/jlcpcb/order_files.py ReceiverServo
  python3 hardware/tools/jlcpcb/order_files.py Scotch

It draws the panel (panel.py), stops if KiCad's checks find an error, then
writes gerbers.zip, bom.csv and cpl.csv in the board's jlcpcb folder.

Every part on the panel gets its own name, as JLCPCB asks: C1 on the first
board is C1_2 on the second. Rotations and centres are changed to JLCPCB's
own, from jlc-corrections.csv (made by jlc_match.py; rerun that when a part changes).
"""
import csv
import json
import math
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

import panel

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def cli(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True, stdout=subprocess.DEVNULL)


def check(pcb, tmp):
    report = tmp / "drc.json"
    cli("pcb", "drc", "--severity-error", "--format", "json", "-o", report, pcb)
    found = json.loads(report.read_text())
    problems = found["violations"] + found["unconnected_items"]
    if problems:
        sys.exit(f"{len(problems)} errors on the panel, first: {problems[0]['description']} {problems[0]['items']}")


def gerbers(pcb, tmp, out):
    files = tmp / "gerbers"
    files.mkdir()
    cli("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "-o", f"{files}/", pcb)
    cli("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm", "-o", f"{files}/", pcb)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files.iterdir()):
            z.write(f, f.name)


def name(ref, board):
    return ref if board == 0 else f"{ref}_{board + 1}"


def parts_and_places(schematic, pcb, tmp, out):
    bom, pos = tmp / "bom.csv", tmp / "pos.csv"
    cli("sch", "export", "bom", "--exclude-dnp", "--fields", "Reference,Value,Footprint,LCSC", "--group-by", "LCSC,Footprint",
        "--ref-range-delimiter", "", "-o", bom, schematic)
    cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--exclude-dnp", "--side", "front", "-o", pos, pcb)
    parts = [r for r in csv.DictReader(open(bom)) if r["LCSC"]]
    fixes = {r["LCSC"]: r for r in csv.DictReader(open(Path(__file__).with_name("jlc-corrections.csv")))}
    code = {ref: r["LCSC"] for r in parts for ref in r["Reference"].split(",")}

    places = defaultdict(list)
    for r in csv.DictReader(open(pos)):
        places[r["Ref"]].append(r)
    boards = max(len(p) for p in places.values())
    wrong = sorted(ref for ref in code if len(places[ref]) != boards)
    wrong += sorted(ref for ref in places if ref not in code and not ref.startswith(("TP", "JP")))
    if wrong:
        sys.exit(f"the parts list and the board don't agree on: {wrong}")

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
                r = sorted(places[ref], key=lambda p: (-float(p["PosY"]), float(p["PosX"])))[b]
                x, y, turned = float(r["PosX"]), float(r["PosY"]), float(r["Rot"])
                fix = fixes.get(code[ref])
                if fix:
                    a, right, down = math.radians(turned), float(fix["Right"]), float(fix["Down"])
                    x += right * math.cos(a) + down * math.sin(a)
                    y += right * math.sin(a) - down * math.cos(a)
                    turned += float(fix["Rotation"])
                w.writerow([name(ref, b), f"{x:.4f}mm", f"{y:.4f}mm", "Top", f"{turned % 360:g}"])
    print(f"{len(parts)} different parts, {len(code)} on each of {boards} boards")


def main(board):
    pcb = panel.main(board)
    out = Path("hardware") / board / "jlcpcb"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        check(pcb, tmp)
        gerbers(pcb, tmp, out / "gerbers.zip")
        parts_and_places(Path("hardware") / board / f"{board}.kicad_sch", pcb, tmp, out)


if __name__ == "__main__":
    main(sys.argv[1])
