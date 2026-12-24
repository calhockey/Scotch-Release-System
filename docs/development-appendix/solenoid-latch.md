# Receiver solenoid latch and its box (fallback)

> **Fallback only: don't make these parts (2026-12-23).** The receiver has moved to a [pull-out pin](../../mechanical/pull-pin/README.md) worked by a servo (Cal, 2026-12-23), with its own box and board. This solenoid latch stays here in case that release fails its tests. Nothing here has been built or tested, and every force is an estimate. **Don't hang anything over people on it.**

[`mechanical/latch`](../../mechanical/latch) models one **receiver** (nickname Scotch): the latch that holds and drops the highline, and the box round it with the electronics. The latch is based on a cabinet-style electric lock. A hook jaw grips the soft shackles that already join two highline sections. A catch, a pawl and a small sear hold the hook shut with no power, and a short solenoid pulse trips the sear. The line load does the rest, and nothing is left on the highline.

**The box is 65 wide × 74 tall × 55 mm deep**, plus the dogbone tab, the jaw and the antenna's dome. It hangs symmetrically: the tab is straight above the shackles.

How the design got here, including the dropped tape-loop version, is in [its history](solenoid-latch-history.md).

## What happens next

Nothing, unless the pull-out pin fails its tests. The home tests of a forged carbon hook and a thick PETG hook are dropped (Cal, 2026-12-23).

If this latch comes back, two things need settling first:

- **The [open faults](#known-faults)** below.
- **How to make the load-carrying parts.** They are drawn in stainless steel, and can only be 3D printed or bought from AliExpress and similar shops. As plain prints, the hook, catch plates, pawls and sear are not safe: the hook would see about 140 MPa at 400 N, and PETG's friction at the notch (about 0.3 to 0.5) is over the 0.26 limit, so the pawl might not open. The manual lever can be printed.

The review of what to print and what to buy, with print-time savings, is in the [printing report](https://claude.ai/artifact/N4auEwcDgAFiLK8JK6Kb8o).

## Known faults

From the [inspection of 2026-12-22](https://claude.ai/artifact/AtMXJzpEaFMuySgj7KtAbw) and the hook stress check after it. **Still open**, to fix if this latch is used:

| Fault | Suggested fix |
|---|---|
| **The solenoid has almost no margin in the worst case at the 400 N release target.** It is about 1.7× as designed (1.6× with a dry sear pin), but only about 1.0× with the coil at 60 °C, a dry sear pin and the pawl tip bearing at the edge of the notch, where it can release only about 410 to 420 N. The force needed rises from 1.7 N at the first push to 4.1 N just before the trip, because the roller's leverage grows as it crosses the ledge | A smaller lock angle or ledge overlap |
| **The steel hook starts to bend at about 570 N** (annealed 316), so it doesn't hold the 1 kN target without a permanent bend | A deeper back wall and bigger inside corners |
| **The latch switch can't tell** whether the sear has re-armed, because it reads the catch | A sensor on the sear |
| **It may not open at the low load of a real release.** The highline is already tensioned, so only the box and a little curtain line pull on it, about 9 to 14 N by estimate. The pawl needs about 9 N to open, or 16 N at friction 0.2 | A lighter pawl spring, or a latch that drives the hook open |

**Fixed in the model on 2026-12-23**, not yet printed or tried:

| Fault | What changed |
|---|---|
| The sear might not click back when re-latched: about 1 build in 4 with 0.2 mm of print error | 0.40 mm of clearance under the pawl tip (was 0.15), and the tip no longer laps over the rim outside the notch, which stopped it just as early. About 1 build in 80 fails now (simulated) |
| No mounts for the custom board, and the USB slot was the Heltec's | Two M2 standoffs, a peg, two LED light pipes through the back lid, a USB opening for the board's port, and a relief from it to the back rim so the USB shell slides in |
| The closed jaw left a 2.9 mm gap at the tip | The keeper's finger is longer and its cheeks pass each side of the hook's tip, 0.4 mm clear, so there is no gap in line with the shackles |
| Three cover holes were the same size as their pins | 4.2 (catch), 4.2 (hook) and 3.2 mm (sear) |
| The latch switch had no mount | Two slots in the bulkhead: 1.5 mm of adjustment each way, M2 screws and nuts |
| The stroke spacer was a closed tube | A C-shaped clip |
| The 3 mm wire hole was too tight for four wires | 5 mm |
| Nothing held the battery | Ribs on the back lid, two clips and a strip of foam tape |

| Latched | Released |
|---|---|
| ![latched](../../mechanical/latch/renders/front_latched.png) | ![released](../../mechanical/latch/renders/front_released.png) |

| Assembly | Mechanism |
|---|---|
| ![iso](../../mechanical/latch/renders/iso_latched.png) | ![mechanism](../../mechanical/latch/renders/iso_mechanism.png) |

| Whole box | Side view |
|---|---|
| ![box](../../mechanical/latch/renders/box_iso.png) | ![box front](../../mechanical/latch/renders/box_front.png) |

## The design as modelled

- **Load path:** the line load sits 6 mm from the hook pivot and the tail roller 13 mm out, so the roller pushes on the catch with 0.46× the load. The catch's 8 mm lever and 13 mm pawl radius take that down to 0.28× at the pawl. The hook pin carries about 1.1× the line load.
- **Hook:** an L-shaped 5 mm stainless plate, tail up into the catch and jaw hanging out through the floor. With a fixed keeper, the jaw closes round the two double-wrapped 3 mm soft shackles that join two highline sections every 50 to 100 m.
- **Catch, pawls and sear:** two 3 mm catch plates, each held by its own pawl with 2.5 mm of engagement. The notch face is tilted so the load pushes the pawls open, and the [sear](#sear-stage-2026-12-21) stops them.
- **Release:** the roller leaves the catch at 45° of hook travel and the hook stops at about 48° against the end of its slot. The open jaw's floor tips 38° down, so the shackles have no hollow to stay in.
- **Attach:** with the jaw open, offer the shackles into its mouth and push up. That swings the hook shut, the roller turns the catch and the pawls click in.
- **Solenoid:** a real Adafruit 412 (Chaocheng TAU0730TM-14: [drawing](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_drawing.pdf), [spec](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_datasheet.pdf)), lying across the top. It has no screws: its back plate and ears sit in a 1.8 mm pocket in the bulkhead, and a pad on the front cover clamps it over a 0.5 mm silicone or foam pad. Check the real part's ears against the print. A spacer on the rod cuts its stroke to 1.7 mm, where it is strong.
- **Dogbone tab:** 20 mm wide, 10 mm thick, with a 10 mm hole rounded 2 mm where the rope bends, for a spliced eye or girth hitch in 12-strand HMPE. Empty, the box leans about 5° sideways and 20 to 25° back (estimate), because the battery and board sit behind the hook.
- **Antenna:** a 54 mm Taoglas TI.08.C.0111 stub ([datasheet](../../hardware/Scotch/reference/TI.08.C.0111_Taoglas_antenna_datasheet.pdf)), the same part as on the transmitter, standing upright inside the box beside the board and battery. It screws onto a CAB.011 bulkhead on a printed shelf. Its top 15 mm stands in a chimney beside the tab, under a smooth domed cap 18.6 mm above the top face, so nothing can snag. See [Whole box](#whole-box-electronics-antenna-battery).
- **Coordinates:** the Python model works in "core" coordinates, the old drawing frame with the catch pivot at the origin. Renders, STEP files and the 3D viewer show the box as it hangs. See `params.py`.

## Files

The design files are in [`mechanical/latch`](../../mechanical/latch).

| File | What it is |
|---|---|
| `params.py` | Every dimension, in one place |
| `step_export.py` | Editable STEP of the whole receiver: `out/step/scotch_receiver_assembly.step` (nested assembly, every part a named solid) and `out/step/parts/*.step` (each made part on its own, in assembly coordinates). See "Editing in CAD" below |
| `latch_model.py` | CadQuery model. `python3 latch_model.py` writes `out/` (STEP assembly and print-ready STLs of every printed part: catch plates and sleeves, pawl, housing) and the renders |
| [`solenoid-latch-history.md`](solenoid-latch-history.md) | Earlier versions, and why each was replaced |
| [`solenoid-latch-parts.md`](solenoid-latch-parts.md) | Parts list for one unit: printed parts with print settings, hardware, electronics |
| `anim.py` | Looping animation of attach, release, reattach (`renders/latch_cycle.gif` and `.mp4`) |
| `render.py` | Headless renderer (numpy z-buffer, no OpenGL) |
| `housing.py` | The PETG tub, front cover and back lid, with insert holes, pins, hook slot, dogbone tab and the antenna's shelf, chimney and cap. `python3 housing.py` exports their STLs |
| `board_envelope.py`, `board_envelope.json` | Reads the receiver board's outline, holes and part sizes from the `.kicad_pcb`. Re-run it after a layout change: `python3 board_envelope.py ../../hardware/Receiver/Receiver.kicad_pcb` |
| `electronics.py` | Envelopes of the receiver board, plugs, battery, light pipes, SMA bulkhead and the 54 mm antenna. `python3 electronics.py` prints the box size and the antenna's clearances |
| `analysis.py` | Loads, release force, drive energy and housing stress (and the old tape loop's strength). `python3 analysis.py` prints its tables and draws the charts. |
| `viewer_export.py`, `viewer/` | Browser 3D viewer. Serve the folder with `python3 -m http.server` and open it |

Setup: `pip install cadquery matplotlib numpy pillow`.

This is a concept model to check proportions and kinematics, not a manufacturing drawing. See [Known faults](#known-faults) before printing.

## Sear stage (2026-12-21)

![sear stage](../../mechanical/latch/renders/sear_stage.png)

Cal chose to add the sear and keep the small JF-0530B-class solenoid, rather than fit a bigger one. That is the Adafruit 412; on 2026-12-22 its real size first put it in a pod below the box, and then the latch was stood on its end so the box hangs symmetrically (see [its history](solenoid-latch-history.md)). The sear's trip arm moved up beside the roller then; the numbers below are for that layout.

**Why the earlier "0.46 N" was wrong.** A sear only cuts the solenoid's work if the line load opens the pawl by itself once the sear lets go. In v3 the pawl leaned 3° the other way: the load pressed it *into* the notch. A sear on that pawl would still have had to lift it against the load, so the solenoid would have needed several newtons anyway. The old figure multiplied two lock-friction terms and missed this.

**What changed:**

- **Notch face tilted 22°.** The face on each catch plate now leans so the load pushes the pawl out of the notch (the pawl leans 15.7° the opening way at the contact). The pawl's tip bears at a defined nose, three quarters of the way up the face, with 3° of relief behind it. Without the nose, the contact point would wander along the face with tolerance and the lean would change by about 14°.
- **The sear.** A 3 mm stainless lever on its own 3 mm pin, right of the pawl tail. A 4 mm stainless ball bearing on its upper arm sits on a ledge cut into the square end of the pawl tail. The ledge leans 2° past neutral, so the load presses the sear onto its stop (a small block on the tub). It holds on its own, and vibration can't walk it off.
- **Fire.** The plunger pushes a nub under the sear's trip arm, 8.5 mm from the sear pivot. After 0.3 mm of free travel it lifts the arm. At 1.24 mm the sear has turned 6.8°, and the roller rolls over the corner of the ledge. The load then opens the pawl, the tail pushes the sear aside (to about 19°), and the hook opens as before.
- **Solenoid** moved under the sear's trip arm. Its stroke is cut to 1.7 mm by a spacer on the plunger, so it works where it is strong.
- **Re-arm.** Push the hook shut and the pawl drops into the notch. With no load, the pawl spring takes the pawl about 0.6° past its loaded seat. That drops the ledge 0.2 mm under the roller, so the sear spring clicks the sear back over the tail.
- **Twin pawls** are now coupled by a 3 mm dowel (the old drive pin is gone), and the **top-right front-cover screw** moved to the bottom right to make room for the sear's swing. The sear pin's front end sits in a pillar inside the cover.

| At 400 N line load | |
|---|---|
| Pawl contact at the notch (both pawls) | 126 N |
| Load on the sear roller | 19 N |
| Trip moment on the sear | 15 N·mm (17 N·mm if the pawl tip bears at the rim edge, the worst case) |
| **Solenoid force needed**, at the first push (1.4 mm gap) | **1.7 N** with the sear pin greased, 2.1 N dry. 4.5 N if the bearing is swapped for a plain roller |
| **Solenoid force needed just before the trip** | **4.1 N** (4.6 N dry), where the 19.7 V dump gives about 7.2 N |
| Available from the Adafruit 412 at 12 V | 1.6 N at the first push: not enough, it would release only about 250 N |
| **Available on the receiver board's 19.7 V, 1000 µF dump** | 4.4 N at the first push. **Margin at the hardest point of the stroke: about 1.7×** (1.6× dry), or 1.3× (1.2× dry) with the coil at 60 °C. **Worst case about 1.0×, so no margin**: hot, dry, and the pawl tip bearing at the edge of the notch |
| Highest line load it can release on the dump | **about 700 N**, 530 N with the coil at 60 °C, or **about 410 to 420 N in the worst case** |
| Solenoid stroke | 1.7 mm rest gap: 0.3 mm free, the sear trips at 1.24 mm, stop at 1.7 mm |
| Manual lever pull at the tab | about 4 N at its hardest point, including the magnet. The sear trips after 3.4° of the lever's 8° |
| Box | the latch stands on its end since 2026-12-22 (see [its history](solenoid-latch-history.md)) |

**Trade-offs, and what to watch on the bench:**

- **The load opens the pawl, not the solenoid or the lever.** After the trip, the pawl opens only while friction at the notch face stays under about 0.26, and the line load is above about 9 N (16 N at friction 0.2) against the light 3 N·mm pawl spring. Cargo hooks work the same way. With hard stainless and a dry-film lube (PTFE or MoS2), friction should sit around 0.1 to 0.15. Bare 316 on 316 can gall well above 0.26, so don't skip the lube (see the parts list's note on steel).
- **No positive drive any more.** In v3, the solenoid and the lever pushed the pawl out. Now, if ice or grit jammed the pawl, neither would force it. That's accepted for the margin it buys, as on cargo hooks. The last resort is still to cut the soft shackles.
- **Check the re-arm.** If the sear doesn't click back over the tail (grit, a weak spring), the pawl opens as soon as load comes on. The latch switch reads the catch, so it can't see this. Until there's a sensor on the sear, check the sear is set before loading. A Hall sensor on the sear is the better choice for the custom board.
- **If the bench margin comes out short:** grease the sear pin, lengthen the trip arm (move the solenoid left, which costs stroke), or fit a solenoid with more force at 1.5 mm. Raising the dump voltage is limited by the 25 V capacitor.

## Manual release (backup if the solenoid can't fire)

![manual release](../../mechanical/latch/renders/manual_release_front.png)

If the solenoid, board or battery fails, someone rolls out to the receiver and pulls the red lever on the front cover. Its tab is low on the left as the box hangs; **pull it sideways, toward the middle of the box** (in the latch's own drawing frame that is "down"). Since the sear stage (2026-12-21) the lever trips the sear, exactly as the plunger does, and the line load opens the pawl and the hook.

- The lever is 2 mm 420 stainless. It turns on the pawl pin, which runs right through the cover and is held by an e-clip. A 3 mm trip pin, pressed into the lever's short arm, comes down through an arc slot in the cover and sits just under a 2 mm dowel standing forward from the sear. Pulling the tab lifts the dowel and turns the sear.
- **Hand force** at the finger tab, 26 mm from the pivot: about 4 N at its hardest point at a 400 N line load, including the magnet. The sear trips after 3.4° of pull, and the pocket allows 8°.
- **No accidental release:** the lever sits flush in a pocket (0.2 mm below the cover face), so webbing slides over it. The tab is at the end of the lever, with a finger scoop under it. It only moves one way. A 5 × 1 mm magnet under the lever holds it flush. Because the pull is now light, the magnet is most of what holds it. If it feels too easy on the bench, use a 6 × 2 mm magnet. With no load, a trip does nothing: the pawl stays shut and the sear clicks back when you let go. The tab has a 3.2 mm hole, so you can add a short pull cord if gloves make the scoop awkward.
- The lever no longer drives the pawl itself, so it can't force a jammed pawl (see the trade-offs above). Last resort, if the hook or pawl is jammed: cut the soft shackles. They're the only part that has to be sacrificed.

## Assembly

Everything goes in along one axis, from the front, into the tub. The springs are wound against fixed parts of the tub, so the cover goes on with no spring fighting you. The only exception is the catch spring, which is wound through the cover after the cover is on.

![springs](../../mechanical/latch/renders/springs_anchors.png)

1. **Inserts:** heat-set the 12 M3 inserts (6 in the front bosses, 6 in the back bosses).
2. **Pins:** press the catch pin (4 × 36, into the boss behind the bulkhead), pawl pin (3 × 28, e-clip groove facing out), hook pin (4 × 30) and sear pin (3 × 26) into their blind holes in the bulkhead. The holes stop 0.5 mm short of the back face, so the pins can't walk out the back. Use a printed jig or the front cover (with no screws in) to hold the pins square while you press.
3. **Solenoid and latch switch:** energise the Adafruit 412 on 12 V and measure the gap between its brass cap and the frame. Print or file the C-shaped stroke clip to that gap minus 1.7 mm (about 3.7 mm) and snap it onto the rod under the cap from the side. Drop the solenoid into its pocket in the bulkhead, cap toward the sear, with the ear plate at the back so the frame and both ears sit in the pocket. Stick a 0.5 mm silicone or foam pad on its front plate (the cover's pad clamps it). Push two M2 nuts into the pockets on the back of the bulkhead, and fit the latch switch over them with two M2 × 10 screws, finger tight. Feed both wire pairs through the 5 mm hole into the electronics bay.
4. **Catch, rear half:** put the rear catch plate on the catch pin. Put the hub sleeve over the pin and the spacer sleeve and 3 × 18 dowel in the plate's spacer hole.
5. **Pawl:** slide the rear pawl onto the pawl pin and drop the coupling dowel into its second hole. Then fit the pawl spring: moving leg resting on the top edge of the pawl tail, fixed leg pointing up. Swing the fixed leg round the post with a pick so it rests against the right-hand side of the post.
6. **Hook:** fit the roller halves on the tail pin, either side of the hook. Lower the hook onto its pin so the rear roller half drops into the rear plate's slot (catch in the latched position). Then fit the hook spring on the hook pin: moving leg on top of the tail, fixed leg wound round onto the side of the screw boss up and right of the pivot (in the drawings; it is the boss on the left wall as the box hangs) with a pick.
7. **Catch, front half:** fit the front catch plate over the pin, sleeve and spacer dowel, with its slot over the front roller half. Then slide the front pawl onto the pawl pin and the coupling dowel, level with the front plate.
8. **Sear:** press the 1.5 × 6 axle (hanging back) and the 2 × 11 sear dowel (standing forward) into the sear. Slide the brass spacer and then the bearing onto the axle. With the pawl latched, lower the sear onto its pin so the bearing drops onto the ledge at the end of the pawl tail and the sear's ear sits under the stop block. Fit the sear spring on the sear pin in front of the sear: moving leg into the sear's hole, fixed leg swung round onto the top of the stop block.
9. **Latch it:** push the hook closed by hand until the pawl clicks into the notch and the sear clicks over the tail. Push the plunger up with a pick: the sear should trip. With no load the pawl stays in, so lift the pawl tail to open the hook, then re-latch. Now slide the switch toward the catch until it clicks just before the pawl drops in, check with a multimeter that it opens again when the hook swings open, and tighten its screws. Don't push it further: at the end of its slots the body touches the catch. Leave it latched: the pawl holds the catch still while you wind the catch spring.
10. **Front cover:** push the magnet into its pocket (a drop of CA). Drop the catch spring into the pocket on the inside of the cover, moving leg pointing back. Fit the cover: the sear pin goes into the pillar, the moving leg into the hole in the front plate, and the fixed leg comes out at the free (clockwise) end of the arc slot. The pad inside the cover presses the solenoid into its pocket. Fit the 6 countersunk M3 screws.
11. **Wind the catch spring:** with pliers, push the fixed leg anticlockwise along the slot (about 57°) and let it spring outward into the bay at the end. To service it, lift it back out of the bay.
12. **Manual lever:** press the trip pin into the lever (flush with its outer face). Feed the trip pin through the arc slot so it sits under the sear dowel, seat the lever on the pawl pin, and fit the e-clip. Pull the lever: the sear should trip. Re-latch.
13. **Electronics bay:** heat-set two M2 inserts in the board standoffs (before step 2 is easiest). Plug the latch, power switch and antenna leads into the board, slide it in over the peg with its USB shell in the relief, and fit two M2 × 5 screws. Push two 2 mm clear rods into the tube on the back lid. Tape the LiPo between the lid's ribs and clips, plug it into J5, and screw the lid on with 6 M3 screws. Don't trap the leads between the battery and the plugs.

**Magnets: where they're worth it.** The lever detent magnet is the only one in the model. It does a job nothing else does cheaply: it holds the lever flush when there's no load. One more is worth considering when the custom board is laid out. A 3 × 2 mm magnet in the rear catch plate and a low-power Hall switch (DRV5032 class, under 1 µA) on the board, right behind the 4 mm bulkhead, would replace the microswitch. That gets rid of the switch's wires through the bulkhead and its moving lever in the wet bay. The magnet is about 6 mm from the board through the bulkhead, so check the field strength before committing. Magnets as push-fit fasteners for the covers aren't worth it: the screws and inserts already hold the covers, and the box must not come open in a fall.

## Editing in CAD (STEP)

`python3 step_export.py` writes:

- **`out/step/scotch_receiver_assembly.step`**: the whole receiver, latched, as a nested assembly. Fusion, SolidWorks, Onshape and FreeCAD open it as components:
  - `housing`: tub, front_cover, back_lid (PETG)
  - `latch`: hook, hook_tail_roller, catch_plate_rear, catch_plate_front, catch_hub_sleeve, catch_spacer_sleeve, pawl, pawl_front, pawl_coupling_dowel_3x18.5, sear, sear_roller_bearing_681X_1.5x4x2, sear_roller_pin_1.5x6, sear_roller_spacer, sear_dowel_2x11, manual_release_lever, manual_trip_pin_3x11, the Adafruit 412 solenoid (frame, coil, armature and cap), solenoid_stroke_clip, microswitch, its lever and screws, the four torsion springs with their legs
  - `fasteners`: pin_catch_4x36, pin_pawl_3x28_eclip, pin_hook_4x30, pin_sear_3x26, the lever's detent magnet, twelve M3 heat-set inserts
  - `electronics`: envelopes for the receiver board and its tall parts, its screws, the mated plugs, the LED light pipes and the LiPo, and the SMA bulkhead, nut and the 54 mm antenna inside
  - `highline_reference`: the two soft shackles and webbing, for fit only
- **`out/step/parts/<name>.step`**: each part you make (housing, hook, roller, catch plates and sleeves, pawls, sear, manual lever) on its own, in the same coordinates as the assembly. A part edited in CAD drops straight back into place.

Coordinates are mm, as the box hangs: +X right, +Y up (tab at the top, highline below), +Z out of the front cover. The hook pivot is at (-21, 0) and the catch pivot 21 mm above it. (The Python model's own "core" frame is the same turned 90° clockwise about the hook pivot, with the catch pivot at the origin.) The pose is latched: hook closed, catch at 0°.

STEP carries solids only, not CadQuery's feature history. In CAD, edit by direct modelling (push/pull faces, Fusion's "Press Pull", SolidWorks "Move Face") or rebuild a part over the imported body. To change a dimension at its source, edit `params.py` and run `python3 step_export.py` again.

## How it works

![latch cycle](../../mechanical/latch/renders/latch_cycle.gif)

The animation shows the design as modelled: attach, release by radio, reattach, and release with the manual lever, with a close-up of the sear. The [Sear stage](#sear-stage-2026-12-21) section explains the release.

## 1. Loads on one receiver

Receivers sit every 50 m along the line, with a few 100 m gaps in the middle of bigger lines (Cal, 2026-12-23). Each receiver carries half of the gap on each side of it, so the load depends on the gaps beside it and not on the length of the line.

The other assumptions: main and backup webbing both hang from the receiver at 35 g/m each. Dynamic factor ×2 (carabiners rolling, jerks while hauling). Wind on both webbings broadside, Cd 1.2. These are calculated, not measured.

| Gaps either side | Line carried | Static | ×2 dynamic | Wind 5 m/s | Wind 10 m/s | Static + wind 10 m/s |
|---|---|---|---|---|---|---|
| 50 m and 50 m | 50 m | 34 N | 69 N | 45 N | 180 N | 183 N |
| 50 m and 100 m | 75 m | 52 N | 103 N | 68 N | 270 N | 275 N |
| 100 m and 100 m | 100 m | 69 N | 137 N | 90 N | 360 N | 366 N |

![loads](../../mechanical/latch/renders/loads.png)

> **The release load below is out of date (Cal, 2026-12-23).** The release happens after the highline is tensioned, at about 9 to 14 N on each box by estimate, not under the highline's weight. The holding loads still apply while the highline is hauled across. See the [pull-out pin's loads](../../mechanical/pull-pin/README.md#loads).

**Design targets: release cleanly at 400 N, hold 1000 N** (Cal raised the release target from 300 N on 2026-12-23). By calculation the model as drawn only just meets the first in the worst case, and it misses the second, because the steel hook starts to bend at about 570 N. Two things to know:

- **Wind matters more than weight.** The 400 N release target covers every spacing at ×2 dynamic and in a 10 m/s side wind. A receiver between two 100 m gaps passes 400 N at about 10.5 m/s of wind broadside to flat webbing.
- Once the mainline is tensioned it carries most of its own weight, so the real load at release time is probably well below the static figure. Measure it with a luggage scale on a real rig.

## 2. Will the solenoid release it under load?

**The solenoid.** The model uses the [Adafruit 412](https://core-electronics.com.au/small-push-pull-solenoid.html), which is a Chaocheng TAU0730TM-14 open-frame push/pull solenoid. Core Electronics stocks it in Australia (about A$16). From the maker's spec and drawing: 12 V, 40 Ω (0.3 A), 4.9 mm stroke, frame 29.7 × 17 × 14 mm, 52 mm long with its cap and tail. I picked it because it's the same small solenoid family as the cabinet lock in the photo, it's cheap and easy to get, and it can push or pull. On 2026-12-22 Cal kept it after a look at smaller solenoids, nitinol wire and a gearmotor.

**The catch with small solenoids** is that their force depends heavily on stroke. The maker gives **about 0.5 N at 4 mm** and at least 5 N closed. The model fits a curve through those two points:

```
F(gap) = 5 N × (1.85 / (gap + 1.85))²     at 12 V, ×2.7 with the 19.7 V capacitor dump
```

Release friction peaks right at the start of the stroke, when the gap is widest, so that is the force that counts.

The force needed at the pawl, and through an optional sear, is:

```
pawl load      N   = F_line × ratio × a / r_c
at pawl tail   F_t = N × r_p × (μ + tan β) / r_s + pawl spring
```

The sear stage (E) is worked out differently, because the load opens the pawl:

```
sear load      F_s = M_open / arm                 (M_open: the load's opening moment on the pawl)
trip moment    M_t = F_s × (ρ × (sin λ + μ_b × r_b / R) + μ_s × r_s) + sear spring
solenoid       F   = M_t / 8.5 mm                 (λ = 2° lock, ρ = 11 mm to the roller, bearing μ_b ≈ 0.01)
```

| Design | Solenoid stroke | Needed at 400 N | Available at 12 V | Available, 20 V dump | Max release, 12 V | Max release, 20 V |
|---|---|---|---|---|---|---|
| A: cabinet lock as bought (estimated) | 4.0 mm | 82 N | 0.50 N | 1.4 N | 0 | 0 |
| B: v3 model, sliding pawl (μ 0.15, β 3°) | 5.2 mm | 13.8 N | 0.34 N | 0.93 N | 0 | 0 |
| C: B + roller on the pawl tip (μ 0.02) | 5.2 mm | 5.6 N | 0.34 N | 0.93 N | 0 | 0 |
| D: B + 3-ring stage, 1:15 | 5.2 mm | 1.9 N | 0.34 N | 0.93 N | 0 | 0 |
| **E: sear stage (this model), bearing roller, sear pin greased** | **1.4 mm** | **1.7 N, rising to 4.1 N** | **1.62 N** | **4.37 N, rising to 7.2 N** | **249 N** | **718 N** |
| E: same, sear pin dry | 1.4 mm | 2.1 N, rising to 4.6 N | 1.62 N | 4.37 N, rising to 7.2 N | 222 N | 643 N |
| **E: worst case: dry, coil at 60 °C, pawl tip bearing at the rim** | 1.4 mm | 2.4 N, rising to 5.3 N | 1.22 N | 3.27 N, rising to 5.4 N | 138 N | **410 N** |
| E: fallback, plain roller on a dry pin | 1.4 mm | 4.5 N, rising to 5.2 N | 1.62 N | 4.37 N, rising to 5.0 N | 130 N | 386 N |

(A to D updated 2026-12-21 for the hook, the 2.5 mm notch and the 18 mm pawl tail: the direct drive needs a 5.2 mm stroke because the deeper notch needs the pawl to turn 16.9°. E is the sear stage as modelled on 2026-12-21; its stroke is the gap at the first push, after 0.3 mm of free travel. E's available force was updated on 2026-12-22 to the maker's 0.5 N at 4 mm (it was 0.5 N at 5.5 mm, from a shop listing). A to D use the same curve since 2026-12-23, when the table also moved from 300 N to 400 N. E was updated again for the symmetric layout's 8.5 mm trip arm (it was 6.7 mm). The "20 V dump" column is the receiver board's 19.7 V. An earlier version of this table gave E as 0.46 N at a 1.5 mm stroke: that was wrong, see the sear stage section.)

The E rows were corrected on 2026-12-23: the force needed rises through the stroke, so the margin and the largest loads are taken at its hardest point, where the roller reaches the ledge's corner. The chart shows the margin there. At 300 N, the target before 2026-12-23, the margins were 2.3× as designed and 1.3× in the worst case; the inspection's separate estimate there was 2.3× and 1.4×.

![release force](../../mechanical/latch/renders/release_force.png)

What the numbers say:

- **An off-the-shelf cabinet lock will stall under load.** It can't release any useful load. That matches how those locks behave when a door is pushed against them.
- **Driving the pawl directly with the small solenoid doesn't work.** Even with good geometry and a roller (C), it needs 5.6 N at a 5.2 mm stroke, and this solenoid only gives about 0.9 N there when overdriven. An earlier version of this README assumed 5 N at 5 mm, which was too optimistic.
- **Done: the sear stage (E).** The solenoid now only trips a sear, over a short stroke where it is strong, and the load opens the pawl. It needs 1.7 N at the first push at 400 N, rising to 4.1 N at the trip. The receiver board's 19.7 V dump covers that with a margin of about 1.7×, but about 1.0× in the worst case, so the sear needs an easier trip (see [Known faults](#known-faults)). A plain 12 V isn't enough, so **keep the boost and the dump** if this latch stays. The ball-bearing roller matters: a plain roller roughly doubles the force needed.
- **A 3-ring stage (D)** on the old direct drive doesn't work with this solenoid either, and it puts more parts on the highline side. The sear does the same job inside the box.
- Don't set the pawl or sear angle β to zero or negative to save force. With zero or negative β, tolerance or wear can let the load push them open by themselves.
- **Keep springs light.** The sear spring (about 2 N·mm) adds 0.3 N at the plunger. The pawl spring (about 3 N·mm) sets the lowest line load at which the pawl still opens after the trip, about 9 N.

Measure the real solenoid force at a 1.4 mm gap, at 12 V and on the 19.7 V dump (a kitchen scale and a feeler gauge will do), before trusting any of this.

## 3. Solenoid drive and battery

Two workable options on a single Li-ion cell:

| | 12 V coil, boost + capacitor (recommended) | 5 V coil straight off the cell |
|---|---|---|
| Circuit | Small boost converter (TPS61040 class) charges 1000 µF / 25 V to 20 V. A logic-level MOSFET dumps it into the coil. Flyback diode across the coil | MOSFET plus flyback diode, with 1000 µF or more on the battery rail by the driver |
| Peak current | 0.5 A from the capacitor into the 40 Ω coil. The cell only sees the slow recharge | 0.74 A from the cell (5 V coil of about 5 Ω) |
| Force | About 2.8× rated in the first ~20 ms (overdrive: force scales with current squared; τ = 40 ms) | About 55 % of rated (3.7 V into a 5 V coil) |
| Energy per fire | 0.20 J, about 0.02 mAh | About 0.02 mAh per 100 ms |
| Notes | Fully charged once the cap is full; the coil can't overheat because the cap empties | Simpler, but the cell sag can brown out the ESP32 |

Either way, the battery cost of a release is negligible. A 1500 mAh cell could fire about 4000 times on 5 % of its charge. The week-long battery budget is set by the radio, not the latch.

The custom receiver board uses the boost and capacitor ([values and reasons](solenoid-receiver-board.md#solenoid-supply-and-driver)). It follows the arm/fire protocol:

- **ARM** turns the boost converter on and charges the capacitor (about half a second on the custom board).
- **FIRE** pulses GPIO6 into the MOSFET.
- **Disarm or timeout** turns the boost off, so nothing draws current while holding. Treat the capacitor as live for 30 s after a disarm.

## Whole box: electronics, antenna, battery

`electronics.py` places envelopes of the parts round the latch:

| Part | Size (mm) | Source |
|---|---|---|
| Receiver board v0.2, with 8 mm for parts and mated plugs | 69 × 38.5 × 1.6 | [board file](solenoid-receiver-board.md#layout-v02-2026-12-22), read by `board_envelope.py` |
| 1S LiPo, about 1500 mAh (803450 size) | 50 × 34 × 8 | design doc estimates about 975 mAh a week with the LNA bypassed |
| Taoglas TI.08.C.0111 868/915 MHz stub, SMA male | 54.5 ± 3 long, 7 ± 1 dia | Taoglas drawing |
| Taoglas CAB.011 pigtail, U.FL to SMA female rear-mount bulkhead | 8 hex × 3.4, 11.4 thread, crimp and heat-shrink 17 ± 5 behind the hex | Taoglas drawing |
| Adafruit 412 solenoid (TAU0730TM-14), across the top of the latch bay | frame 14 × 29.7 × 17, 52 long with cap and tail | maker's drawing |
| 1000 µF 25 V capacitor (C19), on the board | 10 dia × 10.2 | board parts list |

Layout, with the box hanging from the dogbone:

- The latch is at the front, standing on its end (2026-12-22): hook pivot at the bottom, catch above it, the Adafruit 412 lying across the top. The hook's jaw hangs out through the floor, under the middle of the box.
- The receiver board stands on its end behind the latch's base plate, on 2.5 mm standoffs, with a hole round the catch pin's rear boss. Its USB-C faces down through the floor, so charge the unit off the line.
- The LiPo stands at the back.
- The antenna stands upright in the strip beside the board and battery, on a shelf inside the tub; its top stands in a chimney on the top face under a domed cap.

**Result: 65 wide × 74 tall × 55 deep outside, with 2 mm walls, plus the tab, the jaw and the antenna's dome.** The depth is the biggest dimension: 27.5 mm from the back of the bulkhead to the front of the cover for the latch, and 27.7 mm behind it for the board, plugs, battery and back lid.

**Antenna fitting.** The bulkhead's 8 mm hex goes under the shelf, with the washer and nut on top and its stiff tail hanging down to 4 mm above the floor. Drop the antenna in through the chimney, start it by hand through the open back and nip it with an 8 mm spanner. The 95 mm cable reaches the board's U.FL socket with about 25 mm spare: tuck the slack against the bulkhead, away from the tall capacitor C19. Keep the solenoid, switch and battery wires out of the antenna's strip. The cap is held by a dab of silicone or glue; cut it to swap the antenna.

**Range.** The stub needs no ground plane, but it is about 3 dB weaker than the whip it replaced (39 % against 80 % efficient), and being inside beside the board and battery is assumed to cost another 3 to 10 dB. With stubs on both units, flat-ground range is estimated at 3 to 4.5 km at SF9 and about 5 km at SF10 to SF12 (see the [main README](../../README.md#radio-link-budget)). Check it on the bench: with two Heltecs, compare the signal strength with the stub in the printed box and in free air at the same spot.

Further ways to shrink it:

| Change | Saves |
|---|---|
| Side-entry battery and solenoid plugs on the board, in place of the upright ones | probably 2 to 3 mm of depth (not modelled) |

## Housing (PETG)

The catch return spring is a small torsion spring (6 mm OD, 0.5 mm wire) round the catch pin, in a 2.2 mm pocket in the inside face of the front cover, clear of the throat. An 8 mm boss, 5 mm proud of the cover, keeps the catch pin's blind hole 8.5 mm deep; the spring's wound leg comes out of its slot beside the boss.

`housing.py` builds three printed parts, held together with M3 screws into brass heat-set inserts:

| Part | What it does | Fixings |
|---|---|---|
| **Tub** | Walls, floor with the slot the hook swings in and the keeper, the solenoid's pocket in the bulkhead, the dogbone tab (20 mm wide, 10 mm thick, 10 mm hole, 6 mm root fillets), the antenna's shelf and chimney, the USB-C charging port, and the 4 mm **bulkhead** that the latch is built on (it is the latch base plate), with the catch pin's 5 mm boss behind it | M3 heat-set inserts: 6 for the front cover, 6 for the back lid |
| **Front cover** (4 mm) | Closes the latch bay, carries the front ends of the catch, hook, pawl and sear pins, and clamps the solenoid with a pad on its inside | 6 × M3 × 10 countersunk |
| **Back lid** (2.5 mm) | Closes the electronics bay. No gasket | 6 × M3 × 8 |
| **Antenna cap** | 15 mm dome that closes the antenna's chimney | Pushed in, held by a dab of silicone or glue |

![exploded](../../mechanical/latch/renders/housing_exploded.png)

![front open](../../mechanical/latch/renders/housing_front_open.png)

**Inside:**
- The catch turns on a **4 mm hardened steel dowel**, the pawl and sear on 3 mm ones, the hook on 4 mm. Each dowel sits in a blind hole in the bulkhead and another in the front cover, so the cover traps them. Only the pawl pin needs an e-clip, for the manual lever.
- The solenoid's back plate and both ears sit in a 1.8 mm pocket in the bulkhead, and the cover's pad clamps its front plate. The latch switch screws to the bulkhead beside the catch, on slots.
- The [receiver board](solenoid-receiver-board.md) sits on two 2.5 mm standoffs and a peg on the back of the bulkhead, with its USB-C port at the floor (the left wall in the drawings). The LiPo sits behind it, held on the back lid by ribs, two clips and 1 mm foam tape. Two 2 mm clear rods in the lid show the red and green LEDs. The box no longer fits a Heltec.

**Water:** the box isn't waterproof and doesn't need to be (Cal, 2026-12-23).
- The latch bay is open at the bottom (the hook's slot). There is a second small hole in the floor at the other end.
- Everything electronic is behind the bulkhead, under the back lid. Nothing is sealed.
- The antenna's chimney is closed by its cap. The SMA bulkhead is inside the box, on its shelf.
- The solenoid and switch wires go through one 5 mm hole in the bulkhead.
- **Charging:** the board's USB-C port lines up with an opening in the floor, facing down. The board charges the LiPo from any USB-C charger or power bank.

![usb](../../mechanical/latch/renders/housing_usb.png)

**Print orientation:** print the tub standing on its back opening. Then every layer is a slice across the box's depth, and the hanging load (top to bottom) runs along the layers, not across them. PETG is weakest between layers. The tab's back slope and the antenna's chimney need no support (the shelf prints as a wall); the bulkhead and the catch pin's rear boss under it need the same support as before. Print the covers flat. 5 perimeters and 40 % infill or more round the pins and the tab.

**Load path:** shackles → hook → hook pin (about 1.1× the load) and tail roller (0.46×, sideways) → catch plates → catch pin, pawl and pawl pin → bulkhead and front cover → tub walls → tab → dogbone.

### Strength in PETG

Bearing stress where each pin presses on the printed housing, and the tab's mean stress, in MPa. Per newton of line load the hook pin carries 1.10 N (0.54 N before the latch stood on its end), the catch pin 0.77 N and the pawl pin 0.27 N. `python3 analysis.py` prints this table (section 5).

| Where | 160 N (above 100 m gaps at ×2, 137 N) | 400 N (release target) | 1 kN (hold) |
|---|---|---|---|
| Hook pin (4 mm) in the bulkhead boss | 2.7 | 6.7 | **16.7** |
| Hook pin (4 mm) in the front cover, 7 mm (5 mm boss) | 2.4 | 6.0 | 15.0 |
| Catch pin (4 mm) in the bulkhead and rear boss, 8.5 mm | 1.9 | 4.7 | 11.7 |
| Catch pin (4 mm) in the front cover boss, 5.8 mm | 2.6 | 6.5 | **16.2** |
| Pawl pin (3 mm) in the bulkhead | 2.2 | 5.6 | 14.0 |
| Dogbone tab across the hole, and the crown in shear | 1.7 | 4.1 | 10.4 |

PETG takes about 40 MPa in bearing for a short pull and about 12 MPa held for days (creep, and less in hot sun). So the housing is comfortable at the release load and at the section's weight, and should hold 1 kN for a short spike. That is the housing alone: the steel hook starts to bend at about 570 N. For 1 kN held for hours, the hook pin's bulkhead boss, the cover's catch boss and the pawl pin are the first places to creep. The tab's hole edge sees about 2.5× its mean stress, about 26 MPa at 1 kN. Before the 4 mm catch pin, the catch pin was 40 to 43 MPa at 1 kN.

If more is needed later, a 1.5 mm stainless strap on the outside of the front cover, through the catch and pawl pins and up to the tab, puts the load in metal and leaves the PETG only locating.

The model has been checked for interference between every pair of parts (latch, electronics, housing, pins). Re-checked on 2026-12-23 with the receiver board, its mounts, the switch and the longer keeper: latched, tripped, the pawl opening, the hook swinging to 48°, the re-arm, and the board and the lid going in from the back. The part heights are typical figures; measure the mated plugs on the real board. Before that it was checked on 2026-12-22 for the symmetric layout (latch on its end, solenoid clamped in its pocket), before that for the Adafruit 412 in its pod, after the tab, 4 mm catch pin and SMA turret (the antenna inside was checked against everything near it: no overlaps), and on 2026-12-21 for the sear stage: latched; fired with the plunger at its stop; the manual lever pulled; the pawl opening in steps to 16.9°; the hook swinging open in steps to 48°; and the re-arm, with the pawl coming home. All clear, for perfect parts; print error is covered in [Known faults](#known-faults). Past 48.5° the jaw's back meets the end of its slot, which is the hook's stop. The one contact is meant: at the instant of the trip, the roller rolling over the ledge corner needs the pawl to close about 0.2° (lifting the load a hair). That's the sear's 2° lock, and the hook and catch have room to close that far. The only overlaps left are parts inside their own assembly, like the coil and armature inside the solenoid frame, the inserts melted into their holes, and the shackle bundle resting on the jaw.

Hardware per receiver: see [BOM.md](solenoid-latch-parts.md).

## 4. Firmware

The custom receiver board's build (`receiver_board`) charges the solenoid supply on ARM, refuses to fire until it is charged, and pulses the coil for 80 ms. How it behaves is in the [main README](../../README.md#custom-receiver-board-how-it-arms). The board reads the latch switch on IO5.

Ideas not built yet:

- On ARM, refuse or warn if the latch switch reads open ("not loaded").
- After FIRE, stop the pulse as soon as the switch opens and report RELEASED. If it is still closed at the end, report STUCK, and perhaps retry once after the capacitor recharges.
- Read a sensor on the sear, so a unit that hasn't re-armed can't be loaded.

## Bench steps, if this latch is used

1. Decide how to make the hook, catch plates, pawls and sear, and fix the [open faults](#known-faults).
2. Measure the solenoid's force at a 1.4 mm gap, at 12 V and on the 19.7 V capacitor dump. Check the plunger's 0.3 mm free travel with a feeler gauge.
3. With the chosen parts, hang weights from the hook and find: the load at which the solenoid stalls (cold and warm coil), the lowest load at which the pawl still opens after a trip, and that the sear clicks back every time you re-latch. Repeat with the notch faces wet and gritty.
4. Measure the dogbone load on a real rig, before and after tensioning the mainline.
5. Have a qualified person review the latch and load-test it before any use over people.
