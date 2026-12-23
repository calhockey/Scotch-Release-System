# Scotch: parts list (one unit)

This is the build list for one Scotch box (the **receiver**), as modelled in
this folder: the **hook-jaw version** (2026-12-13), which grips the two soft
shackles at a highline joint, with the **sear stage** (2026-12-21). The
solenoid now trips a small sear instead of driving the pawl. The solenoid is
an **Adafruit 412**, and since 2026-12-22 the latch stands on its end so the box
hangs symmetrically under its tab. On the receiver board's 19.7 V capacitor
dump it should release up to about 0.9 to 1.1 kN of line load (needs 1.3 to
1.6 N at 300 N, gives about 4.4 N). These numbers come
from the model, not from the bench yet: measure the solenoid's force at a
1.4 mm gap and the stall load before you hang a highline on it (README,
"Next steps on the bench").

Changed 2026-12-22: the housing is **PETG**; the dogbone lug is now a slim tab
(10 mm hole, 20 mm wide, 10 mm thick) for a 12-strand HMPE eye; the catch pin
is **4 mm** in deeper bosses (the Heltec build is 5 mm deeper to make room);
and the internal helical antenna is replaced by an **external 915 MHz whip** on
an SMA bulkhead in a turret on the top.

Changed 2026-12-22 (later): the solenoid is the real **Adafruit 412**
(Chaocheng TAU0730TM-14, frame 29.7 × 17 × 14 mm). It first went in a pod
under the box. Then (Cal: "redesign so it hangs symmetrical from the curtain
line") the latch was stood on its end: the box is now a plain **65 wide × 74
tall × 55 deep**, with the tab straight over the jaw. The hook is an L-shaped
5 mm plate (new DXF), the hook pin is **4 × 30** (was 4 × 28) because it now
carries about 1.1× the line load, the sear's dowel is **2 × 11** (was 3 × 11),
and the solenoid is **clamped**, not screwed: it sits in a pocket in the
bulkhead and a pad on the front cover holds it. The M2.5 ear screws are gone.

Changed 2026-12-23 (latest): **no waterproofing** (Cal: "not relevant, drop the
gasket"). The back lid's gasket cord, the USB-C dust plug and the sealing
silicone are gone, and the lid and tub lose the groove and the plug recess.

Changed 2026-12-22: the 198 mm whip is replaced by the **54 mm
Taoglas TI.08.C.0111 stub, inside the box** (Cal: nothing that can snag). It
stands on the bulkhead in a shelf inside the tub; its top 15 mm stands in a
chimney on the top face, closed by a printed domed cap. The SMA turret and
the outside O-ring are gone. The transmitter keeps its whip.

## 1. Printed parts (STLs in `out/`)

| File | Qty | Size (mm) | Print notes |
|---|---|---|---|
| `housing_tub.stl` | 1 | 65 wide × 106 tall × 49 (74 tall without the tab, the antenna's chimney and the keeper) | PETG. Stand it on its back opening, so the tab, the chimney, the antenna's shelf and the walls print upright and the bulkhead bridges. Supports under the bulkhead and the catch pin's boss behind it, the USB-C recess and the keeper's roof. The tab's back slope and the chimney need none. 5 perimeters, 40 % gyroid or more |
| `housing_front_cover.stl` | 1 | 65 × 74 × 9 outside (catch and hook pin bosses 5 mm proud), 19.5 with the sear pillar and the solenoid's clamp pad inside | PETG. Print it inside face up (the pad and pillar stand up from the bed; the outside bosses then need supports), or outside face up with supports under the pad and pillar. Countersinks need no support when the outside faces up |
| `housing_back_lid.stl` | 1 | 65 × 74 × 2.5 | PETG, flat (no gasket groove since 2026-12-23) |
| `housing_antenna_cap.stl` | 1 | Ø15 dome on a Ø12.2 spigot, 12.3 tall | PETG, dome up, 100 %. Pushed into the antenna's chimney, held by a dab of silicone or glue |
| `catch_plate_rear_ss_3mm.dxf` (`.stl` for a bench print) | 1 | 27 × 26 × 3 | **Laser-cut 3 mm stainless** (see the note on steel below). The plate with the switch lobe. The notch face is tilted 22° so the load pushes the pawl open: keep that face flat and its corners sharp |
| `catch_plate_front_ss_3mm.dxf` (`.stl` for a bench print) | 1 | 26 × 26 × 3 | **Laser-cut 3 mm stainless.** Drill the catch spring's leg hole 1.0 mm after cutting |
| `catch_hub_sleeve.stl` | 1 | Ø6.4 × 12.3, 4.3 bore | Spaces the plates on the 4 mm pivot pin. Print upright, 100 % |
| `catch_spacer_sleeve.stl` | 1 | Ø4.5 × 12.3 | Spaces the plates on the spacer dowel. Print upright, 100 % |
| `hook_stainless_5mm.stl` / `.dxf` | 1 | about 58 × 25 × 5, L-shaped (tail up, jaw down as it hangs) | **Laser-cut from 5 mm 316 stainless** (send the DXF). It carries about 1.4× the line load. A PETG print is fine for a bench test at low load only |
| `manual_lever_420ss_2mm.dxf` | 1 | about 49 × 16 × 2 | **Manual release lever. Laser-cut from 2 mm 420 stainless** (magnetic, so the detent magnet holds it; 316 is not). Now has a short right arm that carries the trip pin. Order with the hook |
| `pawl_rear_ss_3mm.dxf` (`pawl.stl` for a bench print) | 1 | about 23 × 14 × 3 | **Laser-cut 3 mm stainless.** Rear pawl. The square end of its tail has the ledge the sear's roller sits on: keep the ledge's outer corner sharp (edge break 0.2 mm at most), because the sear trips when the roller rolls over that corner |
| `pawl_front_ss_3mm.dxf` (`pawl_front.stl`) | 1 | about 15 × 14 × 3 | **Laser-cut 3 mm stainless.** Front pawl: holds the front catch plate. Turns with the rear pawl on the pawl pin and the coupling dowel |
| `sear_ss_3mm.dxf` (`sear.stl` for a bench print) | 1 | about 15 × 16 × 3 | **Laser-cut 3 mm stainless. New.** The sear: pivot hole (3 mm, turns on the sear pin), roller pin hole (1.5 mm press fit), dowel hole (2 mm press fit), spring leg hole (1.0 mm, drill after cutting) |

**Which steel for the catch plates, pawls and sear.** The latch now relies on
the line load sliding the pawl's nose up the tilted notch face, which works
while the friction there stays under about 0.26. Bare 316 on 316 can gall and
go well above that. For the first build, 316 is fine if the notch faces, the
pawl noses and the tail ledge get a dry-film lube (PTFE or MoS2 spray, not
grease, which collects grit). For field units, cut them from a harder grade
(17-4PH aged to H900 after cutting, or 420 hardened) and keep the dry film.

The two catch plates are joined by the 4 mm pivot pin and the 3 mm spacer
dowel through their sleeves, so they can only line up one way. The catch
plates' pivot holes are cut 4.1 mm; ream any hole that is tight 0.1 mm over.
The pivot holes in the plates and the pawl should turn freely, and the
bulkhead holes should be a press fit.

`step/scotch_receiver_assembly.step` is the full assembly and `step/parts/` has each made part, for editing in your own CAD (see the README).

## 2. Hardware

| Part | Qty | Notes |
|---|---|---|
| M3 brass heat-set insert, 4.6 mm knurl, 5.7 mm long | 12 | 6 front cover, 6 back lid. Holes are 4.0 mm, 6.5 mm deep |
| M3 × 10 countersunk screw, stainless | 6 | Front cover |
| M3 × 8 socket or pan head, stainless | 6 | Back lid |
| 0.5 mm silicone or closed-cell foam pad, about 12 × 28 mm | 1 | Between the solenoid's front plate and the clamp pad on the front cover (0.3 mm gap in the model), so the cover holds it firmly in its pocket without rattling |
| 4 mm × 36 mm hardened dowel pin | 1 | **Catch pivot** (was 3 × 28). Blind hole through the bulkhead into the 5 mm boss behind it (8.5 mm of bearing), to the 8.5 mm blind hole in the front cover's boss (5.8 mm of bearing past the spring pocket) |
| 3 mm × 28 mm stainless pin with an e-clip groove about 1 mm from one end (just outside the lever) | 1 | Pawl pivot: blind hole in the bulkhead, through both pawls, through the cover and the manual lever. Or a 3 × 28 dowel with a groove turned in it |
| DIN 6799 e-clip for a 3 mm shaft (size 2.3), stainless | 1 | Keeps the manual lever on the pawl pin |
| 3 mm × 18 mm hardened dowel pin | 1 | Pawl coupling dowel: through the 3.2 mm holes in both pawls, so they turn together, trapped between the bulkhead and the cover (the model shows 18.5 mm; 18 still engages 2.5 mm of the front pawl). Replaces the old 3 × 23 drive pin |
| 3 mm × 26 mm hardened dowel pin | 1 | **Sear pivot.** Blind hole in the boss on the bulkhead to the blind hole in the pillar inside the front cover |
| 2 mm × 11 mm hardened dowel pin | 1 | **Sear dowel:** press fit in the sear's trip arm, stands forward; the manual lever's trip pin lifts it |
| 3 mm × 11 mm hardened dowel pin | 1 | **Trip pin:** press fit in the manual lever (flush with its outer face), down through the arc slot in the cover, under the sear dowel |
| 681X-2Z stainless ball bearing, 1.5 × 4 × 2 mm | 1 | **Sear roller.** Sits on the ledge at the end of the pawl tail. A plain roller would roughly double the solenoid force needed (README section 2) |
| 1.5 mm × 6 mm dowel pin, stainless | 1 | Roller axle, press fit in the sear, hanging back toward the bulkhead |
| 2 mm OD brass tube (0.2 mm wall), 1.3 mm long | 1 | Spacer between the bearing and the sear, on the roller axle (clears the bearing's shield) |
| 5 × 1 mm N52 disc magnet | 1 | Push fit in the pocket floor under the manual lever. Holds the lever flush. With the sear, the lever only needs about 2 N to trip at 300 N, so the magnet is most of what holds it home; if it feels too light on the bench, use a 6 × 2 mm magnet (deepen the pocket) |
| 3 mm × 18 mm dowel pin | 1 | Catch spacer dowel (through both plates) |
| 4 mm × 30 mm hardened dowel pin | 1 | Hook pivot (was 4 × 28): blind holes in the boss on the front of the bulkhead and in the 5 mm boss on the front cover (7 mm of bearing). It carries about 1.1× the line load since the latch stands on its end |
| 4 mm × 18 mm stainless pin | 1 | Hook tail pin |
| 8 mm OD × 4 mm ID stainless or bronze bushing, about 15 mm | 1 | Tail roller: cut into two 6.5 mm lengths, one each side of the hook plate on the tail pin. Their ends sit in the catch plates' slots |
| Torsion spring: hook. 0.8 mm music wire, 7.2 mm mean coil, 3 turns | 1 | Swings the hook open when there's no load. On the hook pin in front of the hook plate. Moving leg: radial 6 mm then bent 3 mm toward the box back, pressing down on the top edge of the hook tail. Fixed leg: straight radial, about 23 mm, resting on the front-cover screw boss up and right of the pivot (on the left wall as the box hangs). Its legs now sit about 55° apart when latched |
| Torsion spring: catch. 0.5 mm music wire, 5.5 mm mean coil, 4 turns | 1 | Opens the catch. In the pocket inside the front cover. Moving leg: radial to 4.2 mm, then 2 mm axial back into the 0.9 mm hole in the front catch plate. Fixed leg: radial to 4.6 mm, then axial forward out through the arc slot in the cover (stands 3 mm proud of the cover, beside the catch boss). Wound 57° into the bay at the end of the slot: about 9 N·mm latched, 3 N·mm open |
| Torsion spring: pawl. 0.6 mm music wire, 6 mm mean coil, 3 turns | 1 | Pushes the pawl into the notch. On the pawl pin above the pawl. Moving leg: radial 5 mm along the top edge of the pawl tail, then bent 2.5 mm down so it presses on that edge (no hole in the steel pawl). Fixed leg: straight radial, 7.5 mm, resting on the post on the bulkhead. **Keep it light: about 3 N·mm latched (about 8° of preload).** A stiffer spring raises the line load below which the pawl won't open after the sear trips (9 N with 3 N·mm) |
| Torsion spring: sear. 0.5 mm music wire, 4.8 mm mean coil, 3 turns | 1 | **New.** Turns the sear back over the pawl tail when you re-latch. On the sear pin in front of the sear. Moving leg: radial, then bent 1 mm back into the 1.0 mm hole in the sear. Fixed leg: radial, bent forward, resting on top of the stop block on the tub's right wall. About 2 N·mm latched |
| Optional: 1.5 mm stainless strap | 1 | Only if 1 kN has to be held for hours: puts the pin loads in metal (README, Strength in PETG) |

The leg shapes above are what the model and the anchors expect. For the first
build, wind them yourself: music wire round a drill bit one size under the coil
ID, legs bent with pliers. For a batch, send the table to a spring maker as
custom torsion springs. The preloads are estimates: tune by feel so the catch
snaps open with no load and the pawl drops firmly into the notch.

## 3. Electronics

The custom receiver board ([`hardware/Receiver/`](../../hardware/Receiver/README.md))
already has the 19.7 V boost, the 1000 µF dump capacitor and the coil driver.
Its solenoid and latch-switch plug J3 (JST-PH, 4 pins) is wired **1 SOL-,
2 SOL+, 3 GND, 4 LATCH** (board v0.2): make the harness to match. The list
below is for the Heltec bench build.

| Part | Qty | Notes |
|---|---|---|
| Heltec WiFi LoRa 32 V4.3.1 (915 MHz) | 1 | Already bought |
| 1S LiPo, about 1500 mAh, 803450 size (50 × 34 × 8), with protection board, JST-PH 1.25 or 2.0 lead to suit the Heltec | 1 | Check the Heltec's battery connector before ordering |
| Taoglas **TI.08.C.0111**, 868/915 MHz stub, SMA male straight, 54.5 × 7 mm (DigiKey, about NZ$15.60) | 1 | Inside the box: screws onto the bulkhead on its shelf and stands vertical, top in the chimney. Drop it in through the chimney, start it by hand through the open back, nip with an 8 mm spanner. Datasheet in `hardware/Scotch/reference/`. Watch for RP-SMA look-alikes: they won't mate |
| Taoglas CAB.011, U.FL (IPEX MHF I) to SMA female rear-mount bulkhead, 95 mm of 1.13 coax | 1 | Pushed up through the shelf's D-hole from below (hex under the shelf), washer and nut on top. The coax bends off at the bottom of the strip and runs to the board's LoRa U.FL socket (about 25 mm spare: tuck it against the bulkhead, away from C19). Keep the solenoid, switch and battery wires out of the antenna's strip |
| Neutral-cure silicone or glue | a dab | Holds the antenna cap in its chimney (cut it to swap the antenna) |
| **Adafruit 412** open-frame push-pull solenoid, 12 V, 40 Ω, 0.3 A (Chaocheng TAU0730TM-14). Core Electronics, about A$16 | 1 | Push mode, lying across the top of the box (cap toward the sear's trip arm), back plate and ears in a pocket in the bulkhead, clamped by the cover's pad. Datasheet and drawing in `hardware/Scotch/reference/`. **Shorten its stroke to 1.7 mm** with the stroke spacer below. Its cap then sits 0.3 mm under the sear's nub (check with a feeler gauge; sand the spacer to adjust) |
| Stroke spacer, 4.6 OD × 3.4 ID tube, about 3.7 mm long | 1 | On the rod between the frame and the brass cap. Print it in PETG (`solenoid_stroke_spacer` in `step/parts/`) or cut it from 3/16" brass tube. Cut it to the energised cap-to-frame gap minus 1.7 mm |
| TPS61040 boost converter (SOT-23-5) with 10 µH inductor, Schottky diode and feedback resistors set for 20 V, or a small ready-made boost module that reaches 20 V | 1 | Enable pin driven by a Heltec GPIO, on only while ARMED |
| 1000 µF 25 V low-ESR electrolytic, 10 × 16 mm | 1 | Pulse capacitor |
| AO3400A logic-level N-MOSFET (SOT-23) | 1 | Low-side switch for the coil, gate on GPIO6 |
| 100 Ω resistor | 1 | MOSFET gate |
| 100 kΩ resistor | 1 | Gate pull-down, keeps the coil off while the ESP32 boots |
| SS14 Schottky diode | 1 | Flyback, across the coil |
| 1 MΩ + 100 kΩ resistors | 1 pair | Capacitor-voltage divider to an ADC pin |
| 470 kΩ resistor | 1 | Bleeds the capacitor when disarmed |
| Omron **D2F-01L** ultra-subminiature hinge-lever switch, gold-alloy crossbar contacts, 12.8 × 5.8 × 6.5 mm, solder terminals (D2F-01L-D3, or D2F-01L-D for the compact tabs) | 1 | Latch sensor, closed when latched. Rated 0.1 A at 30 VDC; Omron's minimum load is 1 mA at 5 VDC. The custom board's 3.3 kΩ pull-up gives 1 mA at 3.3 V, a little under Omron's stated voltage, so the gold contacts matter: don't fit a silver-contact D2F-L. Hinge lever OF 0.78 N max, RF 0.05 N min (D2F-01FL is the 0.25 N low-force version). This is the size the model has; the "SS-5GL style" written here before was wrong, because the SS series is 19.8 mm long and silver-contact at 5 A |
| Small perfboard or a 15 × 11 mm PCB | 1 | Carries the boost, cap and driver beside the Heltec |
| 26–28 AWG silicone wire | short lengths | Coil and switch leads through the bulkhead |

## 4. On the highline

Nothing. The jaw grips the two double-wrapped 3 mm soft shackles that already
join the webbing sections. The model assumes they make a bundle about 12 × 8 mm.

## 5. Not yet in this list

- Check the real CAB.011 and TI.08.C.0111 before printing. The shelf's height
  assumes the pigtail's heat-shrink tail is 17 mm long and straight (the
  drawing allows 17 ± 5); if it is longer, or the antenna is more than 3 mm
  over 54.5, the cap's bore is too short. Then raise `TIP_CLEAR` or lower the
  shelf in `electronics.py`.
- Bench-check the antenna inside the box against the stub in free air (RSSI
  between two Heltecs at the same spot) before ordering receiver boards.

- A re-arm sensor. The latch switch reads the catch, so it shows "closed"
  even if the sear hasn't clicked back over the pawl tail. The sear is what
  holds the load now, so a Hall sensor on the sear (or on the pawl's seat)
  would be the better signal for the custom board.
- A schematic and PCB for the driver.
- The dogbone, rolling carabiner and curtain line.
- A hook stop: the model assumes the hook swings 46° open and stops on the floor slot's end. Check this on the print.
