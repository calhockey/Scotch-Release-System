# Transmitter layout scripts

How the first-pass transmitter layout (hardware/Scotch/Scotch.kicad_pcb, 2026-12-21) was built. They run KiCad 10's Python in the `kicad/kicad:10.0` Docker image, with the project mounted at /w and this folder at /s/lay (paths are hard-coded for that container).

- `pos.py`: every footprint position and rotation, board size. Edit this to move parts.
- `place.py` + `setup.py`: place parts, draw the outline, planes and pours, keep-outs (ESP32 antenna on all layers, E22, edge strip, TPS63802 quiet-ground island), hand-route the TPS63802 loop, then `fanout.py` gives every GND/3V3 pad a via.
- `dsn.py`: export Specctra DSN (outer pours left out so Freerouting routes GND to vias).
- Freerouting 1.9.0: `xvfb-run java -jar freerouting-1.9.0.jar -de Scotch.dsn -do Scotch.ses -mp 40`.
- `imp.py`: import the session, add GND stitching vias, place reference text (`silk.py`), fill zones.
- `all.sh` runs the lot, then KiCad DRC; `drcsum.py` summarises it; `dump.py` + `render.py` draw quick placement plots.

**Don't rerun these over the current board.** The review fixes of 2026-12-22 (USB pair, e-paper boost) were made directly on `Scotch.kicad_pcb`, so the PCB file is now the source of truth and `pos.py` is out of date.
