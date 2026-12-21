# Scotch: parts list (one unit)

This is the build list for one Scotch box, as modelled in this folder: the
**hook-jaw version** (2026-12-13), which grips the two soft shackles at a
highline joint. It is a **bench prototype**: the solenoid drives the pawl
directly. The sear stage (see README section 2) is not modelled yet, so this
build only releases at low line load: about 30 N with the 20 V capacitor dump
(about 85 N with a roller on the pawl tip), and not at all from a plain 12 V
supply. Use it to measure the solenoid's force and the stall
load before you hang a highline on it.

## 1. Printed parts (STLs in `out/`)

| File | Qty | Size (mm) | Print notes |
|---|---|---|---|
| `housing_tub.stl` | 1 | 74 × 71 × 44 (incl. lug and keeper) | ASA. Stand it on its back opening, so the lug and the walls print upright and the bulkhead bridges. Supports under the USB-C recess and the keeper's roof. 4 perimeters, 40 % gyroid |
| `housing_front_cover.stl` | 1 | 74 × 43.5 × 6 (incl. pin bosses) | ASA, flat, outside face down. Countersinks face up |
| `housing_back_lid.stl` | 1 | 74 × 43.5 × 2 | ASA, flat, gasket groove up |
| `catch_plate_rear.stl` | 1 | 27 × 26 × 3 | The plate with the switch lobe. Print flat, 100 % infill. ASA for the bench; nylon (PA12/PA-CF) or steel later |
| `catch_plate_front.stl` | 1 | 26 × 26 × 3 | Flat, 100 % infill |
| `catch_hub_sleeve.stl` | 1 | Ø5.4 × 12.3 | Spaces the plates on the pivot pin. Print upright, 100 % |
| `catch_spacer_sleeve.stl` | 1 | Ø4.5 × 12.3 | Spaces the plates on the spacer dowel. Print upright, 100 % |
| `hook_stainless_5mm.stl` / `.dxf` | 1 | about 25 × 47 × 5 | **Laser-cut from 5 mm 316 stainless** (send the DXF). It carries about 1.4× the line load. A ASA print is fine for a bench test at low load only |
| `pawl.stl` | 1 | 25 × 11.6 × 3 | Flat, 100 % infill. The tip carries the full notch load, so a steel tip or roller is the upgrade |

The two catch plates are joined by two 3 mm dowels (the pivot pin and the
spacer dowel) through their sleeves, so they can only line up one way. Ream the
3 mm holes with a 3.1 mm drill if the pins are tight; the pivot holes in the
plates and the pawl should turn freely, and the bulkhead holes should be a
press fit.

`scotch_latch_latched.step` is the full assembly, for checking in your own CAD.

## 2. Hardware

| Part | Qty | Notes |
|---|---|---|
| M3 brass heat-set insert, 4.6 mm knurl, 5.7 mm long | 8 | 4 front cover, 4 back lid. Holes are 4.0 mm, 6.5 mm deep |
| M2 brass heat-set insert, about 3 mm long | 2 | Solenoid mount in the bulkhead. Check the spacing against your solenoid's mounting holes before inserting |
| M3 × 10 countersunk screw, stainless | 4 | Front cover |
| M3 × 8 socket or pan head, stainless | 4 | Back lid |
| M2 × 4 screw | 2 | Solenoid |
| 3 mm × 28 mm hardened dowel pin | 1 | Catch pivot (bulkhead to the 5 mm blind hole in the front cover boss) |
| 3 mm × 26 mm hardened dowel pin | 1 | Pawl pivot (bulkhead to front cover) |
| 3 mm × 18 mm dowel pin | 1 | Catch spacer dowel (through both plates) |
| 4 mm × 28 mm stainless or hardened dowel pin | 1 | Hook pivot (blind holes in the boss on the front of the bulkhead and in the front cover boss) |
| 4 mm × 18 mm stainless pin | 1 | Hook tail pin |
| 8 mm OD × 4 mm ID stainless or bronze bushing, about 15 mm | 1 | Tail roller: cut into two 6.5 mm lengths, one each side of the hook plate on the tail pin. Their ends sit in the catch plates' slots |
| Torsion spring, about 7 mm OD, 0.6 mm wire, 3 turns | 1 | Hook spring: holds the jaw open when there's no load. Round the hook pivot, in front of the hook plate |
| Torsion spring, 0.5 mm music wire, 6.0 mm OD, 4 turns, straight legs bent axially | 1 | Catch return (opens the catch). Sits in the 6.5 mm pocket in the inside face of the front cover, round the catch pin. One leg goes in the 0.9 mm hole in the cover, the other in the 0.9 mm hole in the front catch plate. Wind it with about 70° of preload when latched |
| Torsion spring, about 6 mm coil, 0.4 mm wire | 1 | Pawl return (pushes the pawl into the notch) |
| 1.5 mm silicone or EPDM cord | about 230 mm | Back lid gasket |
| Silicone USB-C dust plug | 1 | Fits the recess round the charging port |
| Neutral-cure silicone | a dab | Seals the wire pass-through in the bulkhead |
| Optional: MR63 (3 × 6 × 2.5) bearing or a 3 mm pin roller | 1 | Roller on the pawl tip, cuts trip friction |
| Optional: 1.5 mm stainless strap | 1 | Spreads the pin load into the walls, needed for 1 kN hold |

The torsion springs are sized by eye. Any small spring that turns the catch
open and holds the pawl on the rim with a few tens of grams will do for the
bench; buy a mixed assortment.

## 3. Electronics

| Part | Qty | Notes |
|---|---|---|
| Heltec WiFi LoRa 32 V4.3.1 (915 MHz) | 1 | Already bought |
| 1S LiPo, about 1500 mAh, 803450 size (50 × 34 × 8), with protection board, JST-PH 1.25 or 2.0 lead to suit the Heltec | 1 | Check the Heltec's battery connector before ordering |
| 915 MHz helical (spring) antenna, U.FL / IPEX lead, about 6 × 22 mm | 1 | Lies along the top right of the dry bay, beside the boost board |
| Open-frame push-pull solenoid, 12 V, about 40 Ω (Adafruit 412 / JF-0530B class) | 1 | Push mode from below the pawl tail. Also try a 5 V version |
| TPS61040 boost converter (SOT-23-5) with 10 µH inductor, Schottky diode and feedback resistors set for 20 V, or a small ready-made boost module that reaches 20 V | 1 | Enable pin driven by a Heltec GPIO, on only while ARMED |
| 1000 µF 25 V low-ESR electrolytic, 10 × 16 mm | 1 | Pulse capacitor |
| AO3400A logic-level N-MOSFET (SOT-23) | 1 | Low-side switch for the coil, gate on GPIO6 |
| 100 Ω resistor | 1 | MOSFET gate |
| 100 kΩ resistor | 1 | Gate pull-down, keeps the coil off while the ESP32 boots |
| SS14 Schottky diode | 1 | Flyback, across the coil |
| 1 MΩ + 100 kΩ resistors | 1 pair | Capacitor-voltage divider to an ADC pin |
| 470 kΩ resistor | 1 | Bleeds the capacitor when disarmed |
| Subminiature lever microswitch (about 13 × 6 × 6.5 mm, SS-5GL style) | 1 | Latch sensor, closed when latched. GPIO4 with the internal pull-up enabled only while reading |
| Small perfboard or a 15 × 11 mm PCB | 1 | Carries the boost, cap and driver beside the Heltec |
| 26–28 AWG silicone wire | short lengths | Coil and switch leads through the bulkhead |

## 4. On the highline

Nothing. The jaw grips the two double-wrapped 3 mm soft shackles that already
join the webbing sections. The model assumes they make a bundle about 12 × 8 mm.

## 5. Not yet in this list

- The sear stage that lets the solenoid trip the catch at 300 N. Until it is
  modelled, the solenoid stalls above roughly 14 N of line load (40 N with
  the tip roller).
- A schematic and PCB for the driver.
- The dogbone, rolling carabiner and curtain line.
- A hook stop: the model assumes the hook swings 46° open and stops on the floor slot's end. Check this on the print.
