# Receiver layout scripts

How the receiver layout (`hardware/Receiver/Receiver.kicad_pcb`, v0.2, 2026-12-22) was built.
Once the board has been edited by hand in KiCad, that file is the source of truth: don't rerun these over it.

- `pos.py`: board shape, holes and every part position. `build.py`: footprints, nets and outline from the schematic netlist.
- `route.py`: planes, keep-outs and the hand-routed tracks (buck-boost loop, 20 V boost, charger, USB pair, LoRa bus, LED feeds, VBUS, V_SYS, V_CAP, coil, battery), then a via per GND/3V3 pad (`fanout.py`).
- Freerouting 1.9.0 does the slow signals; `routed.ses` is its result. `finish.py` imports it, stitches the ground pours and adds labels (`labels.py`) and the stackup.
- `check.py`: plane gaps, track widths and part-to-pin distances. `run.sh`: the order to run them.
