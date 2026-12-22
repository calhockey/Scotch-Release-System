"""Write the gerber and drill zip JLCPCB needs for the receiver panel.

Run inside KiCad 10's Python from the repo root:
  python3 hardware/tools/receiver-layout/gerbers.py hardware/Receiver/panel/Receiver-panel.kicad_pcb hardware/Receiver/jlcpcb/gerbers.zip
"""
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def main(pcb, out):
    with tempfile.TemporaryDirectory() as tmp:
        cli = ["kicad-cli", "pcb", "export"]
        subprocess.run(cli + ["gerbers", "--layers", LAYERS, "--subtract-soldermask", "-o", f"{tmp}/", pcb], check=True)
        subprocess.run(cli + ["drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm", "-o", f"{tmp}/", pcb], check=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(Path(tmp).iterdir()):
                z.write(f, f.name)


if __name__ == "__main__":
    main(*sys.argv[1:3])
