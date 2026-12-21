# Transmitter housing (handheld remote)

A 3D-printed ASA case for the transmitter PCB (`hardware/Scotch`, first-pass layout in PR 12): **58 × 120 × 30 mm** without the antenna, sealed for outdoor use, with the e-paper behind a UV-stabilised polycarbonate window.

| Front | Back |
|---|---|
| ![front](renders/front_iso.png) | ![back](renders/back_iso.png) |

| Lid off | Section through the middle |
|---|---|
| ![lid off](renders/back_open.png) | ![section](renders/section_x0.png) |

| Front, shell see-through | Shell inside | Lid inside |
|---|---|---|
| ![xray](renders/front_xray.png) | ![shell](renders/shell_inside.png) | ![lid](renders/lid_inside.png) |

## Layout and why

From the top (antenna end) down:

- **ESP32 antenna end is plastic only.** Nothing metal, no battery and no e-paper within 15 mm of the WROOM-1 antenna strip (Espressif keep-out). The lid's top edge is held by two printed hooks instead of screws and inserts. The nearest metal is the USB-C receptacle the layout put high on the left edge (about 15 mm away).
- **USB-C high on the left edge** (KiCad y 121.8, next to the ESP32 USB pins, which keeps the USB pair at about 25 mm), with a tethered TPU bung.
- **SMA bulkhead in the left wall beside the E22**, below the USB-C and about 10 mm from the module's IPEX socket, so the pigtail is short. Use a 915 MHz whip with a 90° swivel so it stands upright whichever way you hold the remote. D-flat hole stops the jack turning.
- **E-paper in the middle**, lying 3.6 mm above the board (it clears the 3.0 mm E22) with its FPC folding back into J1, as the layout assumes. A 1.2 mm wall light tunnel runs from the window down to the glass, and a 0.5 mm foam ring on the tunnel end holds the glass down. The window is 1.5 mm UV-stabilised polycarbonate bonded into a pocket in the front face, which keeps it flush and easy to replace.
- **Status LED light pipe**: a 3 mm clear rod over D3/D4.
- **LiPo behind the board, portrait** (34 wide × 50 tall), lower half only, 28 mm from the antenna. It sits between the four screw standoffs on 1 mm of foam. Its lead goes round the board's bottom edge to J5.
- **Control deck below the board:** ARM toggle on the left in a slot well, so the lever sits below the face and can't be knocked. FIRE (12 mm IP67 momentary) in a 3 mm guard well, so the cap is flush with the face. POWER (sealed sub-mini toggle) is recessed into the bottom end.
- **Light-coloured ASA** keeps the e-paper below its 50 °C limit in sun. An optional magnetic sun cover goes over the window.

Total depth: 3 mm lid + 1 mm foam + 8.5 mm battery space + 0.5 mm + 1.6 mm PCB + 12.5 mm over the board + 3 mm front = 30.1 mm. The 12.5 mm over the board is set by the mated vertical JST-PH plugs on J3/J5 (about 10.5 mm plus the wire bend). Side-entry JSTs would make it about 3 mm thinner.

## PCB interface (agreed with the layout thread, 2026-12-21)

1. **USB-C on the left edge, high:** J2 centred at KiCad y 121.8 (board y 20.2), opening facing −X. The bottom edge is blocked by the control deck and the top edge is the antenna. If it moves, change `USB_SIDE`, `USB_Y`, `USB_Z` in `params.py` and run `export.py`.
2. **Four M3 holes** (3.2 mm NPTH, 7.2 mm circle clear of top-side parts for the front-shell bosses):

   | Hole | KiCad (mm) | Board coords |
   |---|---|---|
   | H1 | (104.0, 178.0) | (−22.0, −36.0) |
   | H2 | (148.5, 145.5) | (22.5, −3.5) |
   | H3 | (104.0, 154.0) | (−22.0, −12.0) |
   | H4 | (147.6, 180.1) | (21.6, −38.1) |

3. Optional: side-entry JSTs for J3/J5/J6 would make the case about 3 mm thinner.

## How it goes together

Tools: soldering iron with an M3 insert tip, 2 mm hex key, craft knife.

1. **Inserts:** heat-set 6 brass M3 × 5.7 inserts: 4 into the PCB bosses (they open toward the back) and 2 into the deck bosses at the rim.
2. **Window:** clean the pocket and the PC with IPA. Stick the VHB ring into the pocket, press the window in and hold it for 30 s. (Or use a bead of clear neutral-cure silicone and leave it 24 h.) Stick a 0.5 mm closed-cell foam ring on the end of the tunnel.
3. **Light pipe:** push the 3 mm rod in from the front so it is flush, and seal it from inside with a dot of clear silicone or UV glue.
4. **Controls:** fit ARM (lever up = ARMED), FIRE and POWER with their O-rings on the outside and nuts inside. Fit the SMA bulkhead from outside with its O-ring. Solder the ARM/FIRE harness to the JST-PH 3-pin plug and the POWER harness to the JST-ZH 2-pin plug.
5. **E-paper:** put a 0.5 mm foam pad on top of the E22 and two thin foam pads on the board under the right half of the glass. Lay the glass on them and fold the FPC into J1.
6. **PCB:** plug in J3 (ARM/FIRE), J6 (POWER), the IPEX pigtail and the battery on J5 **while the board is still in your hand**. J5 is on the front of the board and can't be reached once the board is in. Lower the board face down onto the four bosses, with the battery lead going round the bottom edge.
7. **Battery:** lay the LiPo on the back of the board, lead end down. Stick 1 mm foam inside the lid's battery ribs. Put a 1 g silica gel sachet in the space above the battery.
8. **Lid:** press the 1.5 mm silicone cord into the lid groove (about 340 mm long, butt-joined at the bottom with a dot of silicone glue). Hook the lid's top edge in first, then swing it shut. Fit 4 × M3 × 20 countersunk screws through the standoffs and the board into the PCB bosses, and 2 × M3 × 10 into the deck corners. Tighten until the lid is flat, then stop, because the inserts strip easily in ASA.
9. **USB bung:** push the tether peg through the small hole beside the port from outside, then press the bung in.

To service it, take out 6 screws and lift the lid. The battery lifts out on its lead and the board lifts out with nothing else to undo.

**Magnets:** used in one place only, the optional sun cover: two 6 × 2 mm N52 discs glued into the front face, with two in the cover set opposite pole up. A magnetic cover needs no hinge to break or rails to fill with grit, and you can pull it off one-handed. They are not used to hold the lid (that needs screw clamping for the gasket) or the USB bung (a tethered TPU bung seals better).

## Printing

| Part | Material | Orientation (STL already oriented) | Notes |
|---|---|---|---|
| `shell` | ASA, light grey/white | Front face on the bed | 0.2 mm layers, 4 walls, 5 top/bottom, 30 % gyroid, enclosure, no supports. The window ledge and USB/SMA holes bridge fine. About 46 g |
| `lid` | ASA | Outer face on the bed | Same settings. About 22 g |
| `usb_bung_tpu` | TPU 95A | On its side | 100 % infill |
| `sun_cover_optional` | ASA | Outer face on the bed | Glue the magnets in after printing |
| window | 1.5 mm UV-stabilised polycarbonate | Laser cut from `out/window_pc_1.5mm.dxf` (35 × 35 mm, R1) | Plain clear PETG/PLA/acrylic passes UV. Get UV-stabilised PC, or stick UV-cut film to the inside |

The ASA shell is RF-transparent. Don't use a carbon-filled filament: carbon conducts and detunes both antennas.

## Bill of materials (housing only)

| Qty | Part | Spec |
|---|---|---|
| 1 | Shell, lid | printed ASA |
| 1 | USB bung | printed TPU 95A |
| 1 | Window | 1.5 mm UV-stabilised PC, 35 × 35 mm |
| 1 | Window tape | 3M VHB 4910 (0.5 mm clear) ring, 34.6 outer / 29.6 inner, or clear neutral-cure silicone |
| 1 | Gasket | 1.5 mm silicone O-ring cord, about 340 mm |
| 6 | Heat-set inserts | M3 × 5.7 brass (4.0 mm hole) |
| 4 | Screws | M3 × 20 countersunk (ISO 10642), stainless |
| 2 | Screws | M3 × 10 countersunk, stainless |
| 1 | FIRE button | 12 mm IP67 momentary, panel ≤ 3 mm, body ≤ 20 mm behind the panel, red cap |
| 1 | ARM toggle | sub-mini SPST/SPDT toggle, 1/4" (6.35 mm) bushing, sealed with a rubber boot (IP67), body ≤ 8 × 13 × 16 mm behind the panel. Anti-rotation tab goes in the 2.6 mm hole above the bushing |
| 1 | POWER toggle | same toggle as ARM |
| 1 | SMA bulkhead | SMA female bulkhead with O-ring + U.FL/IPEX pigtail (1.13 mm coax, about 50 mm) |
| 1 | Antenna | 915 MHz SMA male whip, 90° swivel, 2-3 dBi |
| 1 | Light pipe | 3 mm clear PC or acrylic rod, 13 mm |
| — | Foam | 0.5 mm foam ring (e-paper), 1 mm foam (battery), small foam pads |
| 1 | Silica gel | 1 g sachet |
| 2 + 2 | Magnets (optional) | 6 × 2 mm N52 discs, for the sun cover |

## Files

| File | What it is |
|---|---|
| `params.py` | Every dimension, in board coordinates (origin at the PCB centre, +Y toward the antenna, +Z toward the screen). Change things here |
| `housing.py` | CadQuery model of the shell, lid, window, gasket, bung and sun cover |
| `electronics.py` | Stand-ins for the PCB and its parts, the battery, e-paper, switches, SMA and whip, for clearance checks |
| `pcb_envelope.py` / `pcb_envelope.json` | Reads the `.kicad_pcb` and stores each footprint's courtyard and an assumed height. Re-run it after a layout change: `python3 pcb_envelope.py ../../hardware/Scotch/Scotch.kicad_pcb` |
| `export.py` | Writes `out/transmitter_housing_assembly.step` (editable, every part a named solid in groups housing / fasteners / electronics), `out/parts/*.step`, `out/stl/*.stl`, `out/window_pc_1.5mm.dxf` |
| `render.py`, `raster.py` | PNG renders in `renders/` |

The STEP files are B-rep solids with no feature history. They open as components in Fusion, Onshape, SolidWorks and FreeCAD. For history, edit `params.py` and run `python3 export.py && python3 render.py` (needs `pip install cadquery`).

Clearance check: against the first-pass layout, nothing intersects except the SMA's round stand-in against its D-flat (intended) and the parts the layout thread is moving to make room for H1/H4 (J5, C26, TP8, TP11, R2).

## Open points

- `pcb_envelope.json` still comes from the first-pass layout. Re-run `pcb_envelope.py` on the final board and the clearance check once PR 12 is final.
- Check the switches you buy against the body limits in the BOM before printing.
- Mated JST heights are estimates (10.5 mm PH, 8 mm ZH). If your plugs and wires need more room, raise `FRONT_CLR`.
- The USB-C is now on the same side as the SMA: swing the whip down while a cable is plugged in.
- BOOT/RESET (SW1/SW2) are inside and face the front, so they can only be reached with the board out. Flashing over native USB doesn't need them.
