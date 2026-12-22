"""Write the gerber and drill zips JLCPCB needs for the receiver board.

Run inside KiCad 10's Python from the repo root:
  python3 hardware/tools/receiver-layout/gerbers.py hardware/Receiver/Receiver.kicad_pcb hardware/Receiver/jlcpcb

"all" is the board as drawn. "economic" has no solder paste on the ESP32's
pads, because that module is soldered by hand: reflowed paste would leave
bumps that stop it sitting flat.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pcbnew

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
HAND_SOLDERED = {"economic": ["U1"], "all": []}


def without_paste(board, refs):
    for ref in refs:
        for pad in board.FindFootprintByReference(ref).Pads():
            layers = pad.GetLayerSet()
            layers.RemoveLayer(pcbnew.F_Paste)
            pad.SetLayerSet(layers)


def main(pcb, out):
    for name, refs in HAND_SOLDERED.items():
        with tempfile.TemporaryDirectory() as tmp:
            board = pcbnew.LoadBoard(pcb)
            without_paste(board, refs)
            copy = Path(tmp) / "Receiver.kicad_pcb"
            board.Save(str(copy))
            files = Path(tmp) / "out"
            files.mkdir()
            cli = ["kicad-cli", "pcb", "export"]
            subprocess.run(cli + ["gerbers", "--layers", LAYERS, "--subtract-soldermask", "-o", f"{files}/", str(copy)], check=True)
            subprocess.run(cli + ["drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm", "-o", f"{files}/", str(copy)], check=True)
            shutil.make_archive(str(Path(out) / f"gerbers-{name}"), "zip", files)


if __name__ == "__main__":
    main(*sys.argv[1:3])
