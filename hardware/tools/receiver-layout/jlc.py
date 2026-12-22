"""Write JLCPCB's parts list and placement files for the receiver board.

Run from the repo root after exporting from KiCad 10:
  kicad-cli sch export bom --exclude-dnp --fields "Reference,Value,Footprint,LCSC" --group-by "LCSC,Footprint" --ref-range-delimiter "" -o bom.csv hardware/Receiver/Receiver.kicad_sch
  kicad-cli pcb export pos --format csv --units mm --exclude-dnp --side front -o pos.csv hardware/Receiver/Receiver.kicad_pcb
  python3 hardware/tools/receiver-layout/jlc.py bom.csv pos.csv hardware/Receiver/jlcpcb

Two sets come out. "all" is everything JLCPCB can fit. "economic" leaves out
the ESP32 (JLCPCB only fits it on the Standard service) and the plug-in
sockets J3, J5 and J6, which are quick to solder by hand.
"""
import csv
import sys
from pathlib import Path

HAND = {"U1", "J3", "J5", "J6"}


def main(bom, pos, out):
    parts = [r for r in csv.DictReader(open(bom)) if r["LCSC"]]
    places = list(csv.DictReader(open(pos)))
    fitted = {ref for r in parts for ref in r["Reference"].split(",")}
    placed = {r["Ref"] for r in places}
    missing = fitted - placed
    if missing:
        sys.exit(f"in the parts list but not placed: {sorted(missing)}")
    out = Path(out)
    out.mkdir(exist_ok=True)
    for name, skip in (("all", set()), ("economic", HAND)):
        with open(out / f"bom-{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
            for r in parts:
                refs = [x for x in r["Reference"].split(",") if x not in skip]
                if refs:
                    w.writerow([r["Value"], ",".join(refs), r["Footprint"].split(":")[-1], r["LCSC"]])
        with open(out / f"cpl-{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
            for r in places:
                if r["Ref"] in fitted - skip:
                    w.writerow([r["Ref"], f"{float(r['PosX']):.4f}mm", f"{float(r['PosY']):.4f}mm", "Top", f"{float(r['Rot']):g}"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
