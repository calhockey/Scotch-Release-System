# JLCPCB order files

One command draws a board's panel, checks it and writes everything JLCPCB needs, for the receiver or the transmitter.
Rerun it after any change to the board or its parts. It runs inside KiCad 10's own Python, from the repo root:

```
python3 hardware/tools/jlcpcb/order_files.py ReceiverServo   # receiver
python3 hardware/tools/jlcpcb/order_files.py Scotch          # transmitter
```

`Receiver` also works, for the earlier [solenoid board](../../../docs/development-appendix/solenoid-receiver-board.md).

- `panel.py` joins two boards in the panel JLCPCB's Standard assembly needs, `hardware/<board>/panel`. Where the tabs go is in `BOARDS` at the top.
- `order_files.py` runs `panel.py`, stops if KiCad's checks find an error, then writes `gerbers.zip`, `bom.csv` and `cpl.csv` in `hardware/<board>/jlcpcb`.
- `jlc_match.py` compares our footprints with JLCPCB's own and writes `jlc-corrections.csv`, the parts JLCPCB turns or centres differently.
  Only needed when a part or its footprint changes. How to run it is at the top of the file. It needs internet access.
