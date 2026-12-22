# Transmitter housing (handheld remote)

> **Status (2026-12-23):** modelled, not printed. It has a few [known faults](#known-faults) to fix before a final print. The receiver's latch review doesn't affect it.

A 3D-printed case (PETG or ASA) for the transmitter PCB ([`hardware/Scotch`](../../hardware/Scotch/README.md)): **landscape, 91 × 80 × 30 mm** without the antenna, sealed for outdoor use, with the e-paper behind a UV-stabilised polycarbonate window. Hold it with the antenna end on the right: ARM is under your left thumb, FIRE under your right.

| Front | Back |
|---|---|
| ![front](renders/front_iso.png) | ![back](renders/back_iso.png) |

| Lid off | Section through the middle |
|---|---|
| ![lid off](renders/back_open.png) | ![section](renders/section_x0.png) |

| Front, shell see-through | Shell inside | Lid inside |
|---|---|---|
| ![xray](renders/front_xray.png) | ![shell](renders/shell_inside.png) | ![lid](renders/lid_inside.png) |

| Screen frame (from behind) |
|---|
| ![frame](renders/screen_frame.png) |

## Layout and why

Landscape (Cal, 2026-12-22). The PCB lies on its side: its antenna edge is the case's right end, and its left edge, where USB-C is, is the case's top. The square e-paper image is rotated 90° in firmware. In the CAD files everything stays in board coordinates (+Y = antenna end = right as held, +X = down as held); only the renders are turned.

- **Right end (ESP32 antenna) is plastic only.** Nothing metal, no battery and no e-paper within 15 mm of the WROOM-1 antenna strip (Espressif keep-out). The lid's edge there is held by two printed hooks instead of screws and inserts.
- **Top face: SMA and USB-C.** The SMA bulkhead is on the top face, 27 mm left of centre as held (below the screen in board coordinates, y −27), so the antenna stands straight up. It's the Taoglas TI.08.C.0111 54 mm stub, the same as the receiver (Cal, 2026-12-23). It moved there from the middle (2026-12-23) because the CAB.011 bulkhead's real body (8 mm hex, crimp ferrule and a 17 mm heat-shrink tail behind it) ran into the light tunnel and screen frame. It now clears the frame and the H1 boss by about 1 mm whichever way its hex sits. The 95 mm pigtail bends back from the end of the tail and runs up the strip between the wall and the screen frame to the E22's IPEX socket (about board (−17.5, 6.6)), about 75 mm of route. USB-C is to the right of the SMA (KiCad y 121.8, which keeps the USB pair to about 25 mm), with a tethered TPU bung. A D-flat hole stops the SMA turning.
- **E-paper in the middle**, lying 3.6 mm above the board (it clears the 3.0 mm E22) with its FPC folding back into J1, as the layout assumes. A light tunnel with 1.2 mm walls runs from the window down to the glass. A printed **screen frame** presses over the end of the tunnel and holds the glass by its edges (open on the FPC side, notched round J3), and a 0.5 mm foam ring between tunnel and glass takes up tolerance. The glass sits 0.3 mm left of J1's centre so its edge clears the J3 header body. The window is 1.5 mm UV-stabilised polycarbonate bonded into a pocket in the front face, so it is flush and easy to replace.
- **Status LED light pipe**: a 3 mm clear rod over D3/D4, to the right of the screen.
- **LiPo behind the board**, at the end away from the antenna, 28 mm from it. It sits between the four screw standoffs on 1 mm of foam. Its lead goes round the end of the board to J5.
- **Control strip along the bottom** (22 mm, beside the board's long edge): ARM toggle bottom-left in a slot well, so the lever sits below the face and can't be knocked (lever up = ARMED). FIRE (12 mm IP67 momentary) bottom-right in a 3 mm guard well, so the cap is flush with the face. POWER is a snap-in mini rocker in the bottom face between them, its bezel sitting in a 1.5 mm recess.
- **Light-coloured filament** (white or light grey) keeps the e-paper below its 50 °C limit in sun. An optional magnetic sun cover goes over the window.

Total depth: 3 mm lid + 1 mm foam + 8.5 mm battery space + 0.5 mm + 1.6 mm PCB + 12.5 mm over the board + 3 mm front = 30.1 mm. The 12.5 mm over the board is set by the mated vertical JST-PH plugs on J3/J5 (about 10.5 mm plus the wire bend). Side-entry JSTs would make it about 3 mm thinner.

## Known faults

From the [inspection of 2026-12-22](https://claude.ai/artifact/AtMXJzpEaFMuySgj7KtAbw). **None of these is fixed in the model yet.** The one fault it found on the board, a diode in the way of the screen's ribbon, is fixed.

| Fault | Suggested fix |
|---|---|
| The screen frame's opening is 12.0 mm and the real ribbon is 12.5 mm wide (the model has 9.6 mm) | Open it to at least 13.5 mm |
| The USB-C socket clears the wall by only about 0.03 mm as the board goes in | A relief channel from the USB opening to the back rim |
| A FIRE button at the old 20 mm depth limit leaves its terminals 0.1 mm from the lid, with no room for wires | Buy one that is 16 mm at most behind the panel, terminals included (the parts list below now says so) |
| The gasket fills 100 % of its groove | Enlarge the groove so the cord fills 75 to 85 % |
| The lid screws and lanyard hole pass inside the gasket line | Sealing washers, and move the lanyard hole outside the seal |
| The display pocket has 0.2 mm per side, the same as the panel's own tolerance | 0.35 to 0.4 mm per side |
| The antenna cable's tail clears the screen frame by 0.89 mm | Acceptable. Check it on the first print |

The [printing report](https://claude.ai/artifact/N4auEwcDgAFiLK8JK6Kb8o) found the case prints without supports. It suggests small changes: stepped ledges for the window, FIRE and ARM recesses, 45° chamfers at the bed, and thicker lid hooks.

## PCB interface (agreed with the layout thread, 2026-12-21)

1. **USB-C on the board's left edge** (the case's top face): J2 centred at KiCad y 121.8 (board y 20.2), opening facing −X. The board's right edge has the control strip beside it and its top edge is the antenna. If it moves, change `USB_SIDE`, `USB_Y`, `USB_Z` in `params.py` and run `export.py`.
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

1. **Inserts:** heat-set 6 brass M3 × 5.7 inserts: 4 into the PCB bosses (they open toward the back) and 2 into the control-strip bosses at the rim.
2. **Window:** clean the pocket and the PC with IPA. Stick the VHB ring into the pocket, press the window in and hold it for 30 s. (Or use a bead of clear neutral-cure silicone and leave it 24 h.) Stick a 0.5 mm closed-cell foam ring on the end of the tunnel.
3. **Light pipe:** push the 3 mm rod in from the front so it is flush, and seal it from inside with a dot of clear silicone or UV glue.
4. **Controls:** fit ARM (lever up = ARMED) and FIRE with their O-rings on the outside and nuts inside. Snap the POWER rocker in from outside (solder its leads first, or use one with 4.8 mm tabs and crimp receptacles). Fit the CAB.011 bulkhead from inside: hex against the wall, flat on the thread lined up with the hole's flat. Outside, put on the O-ring, then the washer and nut, and tighten the nut. That leaves about 5.5 mm of thread for the antenna's nut (it needs about 4.6). Screw the antenna on finger tight. Solder the ARM/FIRE harness to the JST-PH 3-pin plug and the POWER harness to the JST-ZH 2-pin plug.
5. **Screen frame and e-paper:** stick the 0.5 mm foam ring on the end of the light tunnel and press the printed screen frame over the tunnel until it bottoms on the foam (four crush ribs grip it; add a dot of CA if it's loose). On the board, put a 0.5 mm foam pad on top of the E22 and two thin double-sided foam pads under the right half of the glass. Fold the FPC into J1 and lock it, then press the glass onto the pads so it rides with the board.
6. **PCB:** plug in J3 (ARM/FIRE), J6 (POWER), the IPEX pigtail and the battery on J5 **while the board is still in your hand**. J5 is on the front of the board and can't be reached once the board is in. Lower the board face down onto the four bosses, with the battery lead going round the end of the board. The glass drops into the frame's pocket on the way down (the pocket has a 0.6 mm lead-in), so it ends up located by its edges, pressed onto the foam ring from behind by the board, and its FPC leaves through the frame's open side.
7. **Battery:** lay the LiPo on the back of the board, lead end toward the left end (away from the antenna). Stick 1 mm foam inside the lid's battery ribs. Put a 1 g silica gel sachet in the space above the battery.
8. **Lid:** press the 1.5 mm silicone cord into the lid groove (about 325 mm long, butt-joined at the bottom with a dot of silicone glue). Hook the lid in at the antenna end first, then swing it shut. Fit 4 × M3 × 20 countersunk screws through the standoffs and the board into the PCB bosses, and 2 × M3 × 10 into the control-strip corners. Tighten until the lid is flat, then stop, because the inserts strip easily in printed plastic.
9. **USB bung:** push the tether peg through the small hole beside the port from outside, then press the bung in.

To service it, take out 6 screws and lift the lid. The battery lifts out on its lead and the board lifts out with nothing else to undo.

**Magnets:** used in one place only, the optional sun cover: two 6 × 2 mm N52 discs glued into the front face, with two in the cover set opposite pole up. A magnetic cover needs no hinge to break or rails to fill with grit, and you can pull it off one-handed. They are not used to hold the lid (that needs screw clamping for the gasket) or the USB bung (a tethered TPU bung seals better).

## Printing

| Part | Material | Orientation (STL already oriented) | Notes |
|---|---|---|---|
| `shell` | PETG (or ASA), white or light grey | Front face on the bed | 0.2 mm layers, 4 walls, 5 top/bottom, 30 % gyroid, no supports. The window ledge and USB/SMA holes bridge fine. About 45 g in PETG |
| `lid` | PETG (or ASA) | Outer face on the bed | Same settings. About 22 g |
| `screen_frame` | PETG or ASA, black | Sleeve top on the bed, pocket up | 0.15 mm layers, 100 % infill. About 2 g. Test-fit on the tunnel; scale the crush ribs in `params.py` if it's too tight or loose |
| `usb_bung_tpu` | TPU 95A | On its side | 100 % infill |
| `sun_cover_optional` | PETG or ASA | Outer face on the bed | Glue the magnets in after printing |
| window | 1.5 mm UV-stabilised polycarbonate | 35 × 35 mm, R1 corners (outline in `out/window_pc_1.5mm.dxf`). Laser cutting is ruled out, so buy it cut to size or saw and file it from sheet | Plain clear PETG/PLA/acrylic passes UV. Get UV-stabilised PC, or stick UV-cut film to the inside |

**PETG notes** (Cal plans to print in PETG, 2026-12-22):
- Settings: about 240 °C nozzle, 80 °C bed, 30-50 % fan, no enclosure. Dry the filament first (4 h at 65 °C), because wet PETG strings and leaves bubbles, which spoil the gasket face and the window pocket.
- Print the rim face (lid groove side, shell rim) without ironing or Z-hop blobs. It is the sealing surface, so check it's flat and scrape off any zits.
- Heat-set inserts at about 230-245 °C. Press them in slowly and stop flush. PETG flows easily, so let each one cool for 10 s before moving on. The 4.0 mm holes suit PETG.
- Outdoors: PETG handles the heat (glass transition about 80 °C) and is tough, but it yellows and goes brittle in UV faster than ASA. Use white or light grey (the pigment protects it). Reprint the shell if it starts to chalk or crack, or move to ASA or a UV-stabilised PETG for the long term.
- PETG is less stiff than ASA. The 3 mm lid is fine, but don't overtighten the screws or it will bow between them and open the gasket.
- The screen frame's crush ribs are 0.2 mm (`FRAME_RIB`). PETG doesn't crush as readily as ASA, so if it won't go on, print it with `FRAME_RIB = 0.1`.

The shell is RF-transparent in PETG or ASA. Don't use a carbon-filled filament: carbon conducts and detunes both antennas.

## Bill of materials (housing only)

| Qty | Part | Spec |
|---|---|---|
| 1 | Shell, lid, screen frame | printed PETG (or ASA) |
| 1 | USB bung | printed TPU 95A |
| 1 | Window | 1.5 mm UV-stabilised PC, 35 × 35 mm |
| 1 | Window tape | 3M VHB 4910 (0.5 mm clear) ring, 34.6 outer / 29.6 inner, or clear neutral-cure silicone |
| 1 | Gasket | 1.5 mm silicone O-ring cord, about 325 mm |
| 6 | Heat-set inserts | M3 × 5.7 brass (4.0 mm hole) |
| 4 | Screws | M3 × 20 countersunk (ISO 10642), stainless |
| 2 | Screws | M3 × 10 countersunk, stainless |
| 1 | FIRE button | 12 mm IP67 momentary, panel ≤ 3 mm, **≤ 16 mm behind the panel including the terminals**, red cap |
| 1 | ARM toggle | sub-mini SPST/SPDT toggle, 1/4" (6.35 mm) bushing, sealed with a rubber boot (IP67), body ≤ 8 × 13 × 16 mm behind the panel. Anti-rotation tab goes in the 2.6 mm hole above the bushing |
| 1 | POWER rocker | SPST snap-in mini rocker, IP65 sealed (KCD11-size), 19.2 × 12.9 mm cutout, panel 0.8-2.5 mm (the case gives 1.8 mm), body ≤ 18.8 × 12.6 × 18 mm behind the panel. Check the cutout on the one you buy and set `PWR_CUT` to match |
| 1 | Pigtail + SMA bulkhead | Taoglas CAB.011: U.FL (I-PEX MHF I) to SMA female rear-mount bulkhead, 95 mm of 1.13 mm coax, brass nut and washer. 1/4-36 UNS thread in the 6.5 mm D-flat hole (5.8 mm across the flat), 2.5 mm wall |
| 1 | O-ring | nitrile, about 6 mm ID × 1.5 mm, on the outside under the SMA's outer nut/antenna (not supplied with the CAB.011) |
| 1 | Antenna | Taoglas TI.08.C.0111: 868/915 MHz stub, SMA male straight, 54 mm × 7 mm, the same part as the receiver. Stands straight up from the top face. It's about 3 dB down on a half-wave whip (25-39 % efficient in free space), so it costs range (estimated 3 to 4.5 km at SF9 over flat ground, see the [main README](../../README.md#radio-link-budget)). A Taoglas TI.92.2113 198 mm whip screws onto the same SMA if more range is ever needed |
| 1 | Light pipe | 3 mm clear PC or acrylic rod, 13 mm |
| — | Foam | 0.5 mm foam ring (e-paper), 1 mm foam (battery), small foam pads |
| 1 | Silica gel | 1 g sachet |
| 2 + 2 | Magnets (optional) | 6 × 2 mm N52 discs, for the sun cover |

## Files

| File | What it is |
|---|---|
| `params.py` | Every dimension, in board coordinates (origin at the PCB centre, +Y toward the antenna, +Z toward the screen). Change things here |
| `housing.py` | CadQuery model of the shell, lid, screen frame, window, gasket, bung and sun cover |
| `electronics.py` | Stand-ins for the PCB and its parts, the battery, e-paper, switches, SMA and antenna, for clearance checks |
| `pcb_envelope.py` / `pcb_envelope.json` | Reads the `.kicad_pcb` and stores each footprint's courtyard and an assumed height. Re-run it after a layout change: `python3 pcb_envelope.py ../../hardware/Scotch/Scotch.kicad_pcb` |
| `export.py` | Writes `out/transmitter_housing_assembly.step` (editable, every part a named solid in groups housing / fasteners / electronics), `out/parts/*.step`, `out/stl/*.stl`, `out/window_pc_1.5mm.dxf` |
| `render.py`, `raster.py` | PNG renders in `renders/` |
| `viewer_export.py`, `viewer/` | Browser 3D viewer (three.js): `viewer/model.json` + `index.html`. Serve the folder (`python3 -m http.server`) and open it |

The STEP files are B-rep solids with no feature history. They open as components in Fusion, Onshape, SolidWorks and FreeCAD. For history, edit `params.py` and run `python3 export.py && python3 render.py` (needs `pip install cadquery`).

Clearance check, made against the board layout of commit 7111e9c: no part intersects the shell, lid or screen frame. The SMA bulkhead and antenna are modelled at their real sizes (CAB.011 from the Taoglas drawing, the TI.08.C.0111 at 54.5 × 7 mm). The board has changed since (diode D2 moved, and the BOOT and RESET buttons are 0.7 mm lower). Its outline, connectors and holes are the same, but re-run `pcb_envelope.py` and the check before printing.

## Open points

- Check the switches you buy against the body limits in the BOM before printing.
- Mated JST heights are estimates (10.5 mm PH, 8 mm ZH). If your plugs and wires need more room, raise `FRONT_CLR`.
- USB-C sits 47 mm from the SMA on the top face, so a cable plug no longer touches the antenna.
- The E22's IPEX socket is right at the screen frame's edge. Check the mated U.FL plug (about 2.5 mm tall) clears the frame when the board goes in; if it doesn't, plug the pigtail in before the glass and frame meet.
- BOOT/RESET (SW1/SW2) are inside and face the front, so they can only be reached with the board out. Flashing over native USB doesn't need them.
