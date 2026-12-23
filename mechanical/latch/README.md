# Scotch latch: solenoid-tripped hook jaw on the highline's soft shackles

> **Not waterproof (2026-12-23).** Cal: "not sure when waterproofing came in to this, not relevant, drop the gasket". The back lid's gasket groove and cord, the USB-C dust-plug recess and the silicone seals are gone from the model, STLs, STEP files and parts list. The bulkhead stays, because the latch is built on it. Silicone or glue is still used where it holds a part: the antenna cap, capacitor C19 on the board, and the pad behind the solenoid.

> **Antenna inside (2026-12-22).** Cal called the 198 mm whip huge and chose the 54 mm stub, kept inside as far as it goes: "I don't want anything to have the chance of being snagged". The receiver now uses a **Taoglas TI.08.C.0111** (54.5 × 7 mm, 868/915 MHz, SMA male; [datasheet](../../hardware/Scotch/reference/TI.08.C.0111_Taoglas_antenna_datasheet.pdf)). The transmitter keeps its whip.
>
> - **Where:** standing upright in the free strip beside the board and battery (the right side as it hangs), 10 to 11 mm from the board, the battery and the solenoid's frame. It stays vertical, like the transmitter's whip, so the polarisation matches.
> - **Why the top pokes out:** the CAB.011 pigtail's bulkhead (8 mm hex, 11.4 mm thread) and its stiff crimp and heat-shrink tail (17 ± 5 mm) sit in line with the antenna, so the stack is about 84 mm, and the box is 70 mm tall inside. The bulkhead sits in a printed **shelf** inside the tub with its tail hanging down to 4 mm above the floor. The antenna's top 15 mm stands in a 15 mm **chimney** on the top face, beside the tab, closed by a printed **domed cap**. The dome is 18.6 mm above the top face (the tab is 17), smooth, with nothing to hook. Cal chose this over a 15 mm taller box or a flat flex antenna.
> - **Assembly:** lid off, push the bulkhead up through the shelf's D-hole from below, washer and nut on top. Drop the antenna in through the chimney from outside (its 8 mm hex passes the 10 mm bore), start it by hand through the open back, and nip it with an 8 mm spanner. Plug the U.FL into the board (the E22's socket is at about (-12, 9) in latch coordinates, about 41 mm from the bottom of the strip, so the 95 mm coax has about 25 mm spare: tuck the slack against the bulkhead, away from the 10.2 mm tall capacitor C19 at (-27.5, 12.3)). Keep the solenoid, switch and battery wires out of the antenna's strip, short and against the bulkhead. Push the cap into the chimney with a dab of silicone or glue to hold it (cut it to swap the antenna). The cap's bore clears an antenna up to 3 mm over length.
> - **Range:** the stub is about 3 dB down on the whip in free space (39 % vs 80 % efficient). Inside the box, beside the battery and board, it will lose more, probably 3 to 10 dB. On the flat-ground link budget that is roughly 3.5 to 5 km with 10 dB spare, plenty for today's 1 to 2 km lines. **Check it on the bench:** two Heltecs, compare the RSSI with the stub in the printed box against the stub in free air at the same spot.
> - Gone: the SMA turret, the outside O-ring and the 198 mm whip.

> **Hangs symmetrically (2026-12-22).** Cal didn't like the solenoid pod and asked for a box that hangs symmetrically from the curtain line. The latch now stands on its end inside the box: the hook pivot is at the bottom, the catch above it, and the Adafruit 412 lies across the top. The dogbone tab is straight above the shackles' seat in the jaw, and the box is symmetric about that line. ![box](renders/box_iso.png)
>
> - **Box: 65 wide × 74 tall × 55 deep**, plus the tab and the jaw. The pod is gone. Same 4 mm bulkhead, 2 mm PETG walls, same depth.
> - **The hook is now an L.** Its tail points up into the catch and its jaw hangs below the pivot, with the same jaw, keeper and shackle seat. The leverage is the same (the load sits 6 mm from the pivot, the roller 13 mm out), so the catch, pawl and sear carry the same loads as before. What changes is the hook pin: the roller now pushes square to the line load instead of against it, so **the hook pin takes about 1.1× the line load** (0.54× before). It is now a 4 × 30 dowel and its front end sits in a 5 mm boss on the cover (was 2 mm), so PETG bearing is 15 to 17 MPa at 1 kN, the same as the catch pin.
> - **Release:** the hook opens clockwise as before. The roller leaves the catch at 45° and the jaw's back stops against the end of its slot at about 48° (it was 46°, with no real stop). As it opens, the jaw passes out through the bottom-left corner of the box, as it did before.
> - **Sear and solenoid:** the sear's trip arm moved up beside its roller, so the solenoid sits 10.5 mm further along its axis and fits inside the box. The plunger now pushes 8.5 mm from the sear pivot (it was 6.7 mm), so **at 300 N it needs 1.3 N (1.6 N with a dry sear pin): a 3.3× margin on the 19.7 V dump (2.7× dry)**, and it can release about 1.1 kN (0.9 kN dry). The sear trips 1.24 mm into the 1.7 mm stroke. The sear's dowel for the manual lever is now 2 mm.
> - **Solenoid mounting, no screws.** The ears are on the back plate now (on the front they would hit the catch). The back plate and both ears sit in a 1.8 mm pocket in the bulkhead, shaped to them, so the solenoid can't move sideways or along its axis. A pad on the inside of the front cover presses on its front plate. The pad stops 0.3 mm short: fill that with a 0.5 mm silicone or foam pad. The M2.5 ear screws are gone. **Hold the real part against the print to check which side each ear is on.**
> - **Manual lever:** the same lever, but as the box hangs its tab is low on the left and you pull it sideways, toward the middle of the box. About 2 N at 300 N; it trips after 3.4° of its 8°.
> - **Screws:** 6 M3 in the front cover and 6 in the back lid, clear of the hook's swing, the sear's swing and the lever's pocket. The back lid keeps the four bosses that the receiver board's corner notches clear. The drain is in the floor at the far end from the hook slot.
> - **Electronics are unchanged relative to the latch**, so the receiver board's outline is unchanged. As the box hangs, the board stands on its end with **USB-C facing down** through the floor: charge it off the line. The dry bay has about 21 mm of empty space beside the board's end (on the right as it hangs), if the board ever needs to grow (the antenna now stands in it; see the note above).
> - **Model coordinates:** the Python model works in "core" coordinates, the old drawing frame (catch pivot at the origin). Renders, STEP files and the 3D viewer show the box hanging. See `params.py`.

> **Adafruit 412 (2026-12-22).** Cal chose the real Adafruit 412 (Chaocheng TAU0730TM-14: [drawing](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_drawing.pdf), [spec](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_datasheet.pdf)) over smaller solenoids, nitinol wire and a gearmotor, keeping the one sear stage. Its frame is 29.7 × 17 × 14 mm, and 52 mm long with its push cap and armature tail. It first went in a pod below the right half of the box, which the symmetric layout above replaced the same day.
>
> - **Stroke spacer.** A 4.6 mm tube with a 3.4 mm bore on the rod, under the cap, stops the return stroke 1.7 mm short of closed, where the solenoid is strong (left alone it rests 4.9 mm out). Cut it to the cap-to-frame gap measured with the coil energised, minus 1.7 mm: about 3.7 mm. Print it in PETG or cut it from brass tube.
> - **Force, from the maker's numbers.** 0.5 N at 4 mm and 5 N closed give 1.6 N at the 1.4 mm first push on 12 V, and **4.4 N on the receiver board's 19.7 V dump**. These are for a 20 °C coil: at 60 °C the coil's resistance is about 15 % higher and it loses roughly a quarter of its force.

> **Tab, catch pin and antenna (2026-12-22).** Cal will print the housing in **PETG**, so the strength numbers are PETG again.
>
> - **Dogbone tab:** the full-depth lug is now a tab 20 mm wide and 10 mm thick with a 10 mm hole, rounded 2 mm where the rope bends, for a spliced eye or a girth hitch in 12-strand HMPE. It sits on the hook's plane, over the jaw, so the box hangs plumb under load. Since the symmetric layout it is also over the box's middle. Empty (after a release) the box leans about 5° sideways and 20 to 25° back, because the battery and board sit behind the hook's plane (estimate from the model, with the whip it had then). Its back slopes at 45° into the top wall, so it prints without support. About 10 MPa in the tab at 1 kN. ![tab](renders/dogbone_tab.png)
> - **Catch pin 4 mm** (was 3 mm): a 4 × 36 dowel in a 9 mm boss that stands 5 mm behind the bulkhead, and in an 8 mm boss 5 mm proud of the front cover (was 2 mm). PETG bearing at 1 kN is about 12 MPa in the bulkhead and 16 MPa in the cover, down from 40 to 43 MPa. See [Strength in PETG](#strength-in-petg).
> - **The Heltec build is 5 mm deeper.** The Heltec has no room for a hole round the rear boss, so the board, battery and back lid sit 5 mm further back (`electronics.SETBACK`). A custom receiver board with a 10 mm hole round the boss can sit at `SETBACK = 0` and get the 5 mm back.
> - **External whip antenna** (replaced by the stub inside, see the top note): the internal helical is gone. A Taoglas TI.92.2113 915 MHz whip (198 mm, hinged, no ground plane needed) screws onto a Taoglas CAB.011 pigtail (U.FL to SMA female rear-mount bulkhead, 95 mm of 1.13 coax). The bulkhead sits in a 15 mm turret on the top face, at the back, behind the tab. (Since the symmetric layout the solenoid's steel frame lies across the top inside the box, about 18 mm in front of the bulkhead's body with the bulkhead between them, so steel is closer to the whip's base than the 32 mm before. Check the match with the real box.) The hole is 6.5 mm with a D-flat 5.8 mm across, in a 3 mm cap. A nitrile O-ring goes under the nut outside. The bulkhead's shape behind the panel is an envelope until the real part is measured; check the thread leaves at least 4 mm for the whip's nut.

> **Sear stage (2026-12-21).** The solenoid no longer drives the pawl. It trips a small **sear** that holds the pawl's tail on a 4 mm ball-bearing roller, and the line load then opens the pawl. The catch's notch face is tilted 22° to make that happen. The manual lever trips the same sear. At 300 N the solenoid needs **1.3 N over a 1.7 mm stroke** (1.6 N if the sear pin runs dry; 1.7 and 2.0 N before the symmetric layout lengthened the trip arm). With the real Adafruit 412, the receiver board's 19.7 V dump gives about 4.4 N, a 2.7 to 3.3× margin. See [Sear stage](#sear-stage-2026-12-21).
>
> **Changes since this model (2026-12-20).** The enclosure is printed in **PETG** (Cal, 2026-12-22; ASA was considered). Not carbon-filled, so the radio isn't screened. The electronics are moving from the Heltec V4 to a custom board (ESP32-S3-WROOM-1 + E22-900M22S, see [`hardware/Scotch/`](../../hardware/Scotch/README.md)), which saves some depth; the box envelope below still assumes the Heltec. During development the Scotch unit is called the **receiver**.
>
> **Current design (2026-12-13): hook jaw.** Following Cal's sketch, the release no longer uses a TESA tape loop. A 5 mm stainless hook pivots on a 4 mm pin in the box. Its jaw hangs below the box and, with a fixed keeper, closes round the two double-wrapped 3 mm soft shackles that already join two highline sections every 50 to 100 m. The hook's tail carries an 8 mm roller where the tape toggle used to be, and the same rotary catch, pawl and solenoid hold it. Nothing is added to the highline.
>
> - **Load path:** the line load sits 6 mm right of the hook pivot and the tail roller is 13 mm out, so the roller pushes on the catch with 0.46× the load. The catch's 8 mm lever and 13 mm pawl radius take that down to **0.28× the line load at the pawl** (0.62× with the tape loop).
> - **Release:** the line load turns the hook clockwise as soon as the catch lets go. The roller leaves the catch after 45° of hook travel and the hook stops at about 48°.
> - **Angular jaw (no cup):** the jaw is a top bar, a back wall and a flat floor with a square end. Latched, the floor rises 8° toward the mouth so the shackles settle against the back wall (6 mm from the pivot). Open, it tips 38° the other way, so there is no hollow for the shackles to stay in. Dyneema slides on stainless at well under 15°, so they leave once the hook has swung about 20°. Edges are rounded 0.8 mm.
> - **Attach:** with the jaw open, offer the shackles into its mouth and push up. That swings the hook shut, the roller turns the catch and the pawl clicks in.
> - **Solenoid margin with the sear (E):** see the sear stage section. The 0.45 N figure quoted here earlier was wrong.
> - **Box:** 65 wide × 74 tall × 55 deep with the Heltec since the symmetric layout (2026-12-22), plus the tab (over the jaw, so the box hangs plumb), the jaw and the antenna's dome.
>
> The sections below on the TESA loop and the throat describe the previous design and are kept for reference. `analysis.py`'s solenoid table uses the hook lever chain.

A concept model and first-pass engineering numbers for the Scotch release, based on a cabinet-style electric lock: a spring-loaded rotary catch, held shut by a pawl, tripped by a short solenoid pulse. It holds with no power (fail-secure) and only uses the battery to release.

The strike is **tape only**. A loop of **TESA filament tape, 12 mm wide**, is wound 5 times round the highline webbing. At its top end it wraps an 8 mm toggle of tightly rolled TESA, 20 mm long, so a bare 4 mm end sticks out each side of the tape. The catch is two 3 mm plates with the cabinet-lock profile, joined by a hub round the pin and one spacer pin. The plates sit just outside the tape and grip the toggle's bare ends, so they never touch the tape. After release, only tape is left on the highline.

The mechanism plate is **57 × 39 mm**, and the stack is 27 mm deep including the 4 mm PETG bulkhead and cover. The earlier stirrup version was 78 × 70 mm.

**The whole Scotch box comes out at 65 wide × 74 tall × 55 deep**, plus the dogbone tab, the jaw and the antenna's dome, with the Heltec V4, a 1500 mAh LiPo, the boost converter and a 1000 µF capacitor (see [Whole box](#whole-box-electronics-antenna-battery)). The previous version, with 20 mm tape, a 69 mm flexible antenna and 3000 mAh, was 72 × 76 × 45 mm (about 245 cm³).

| Latched | Released |
|---|---|
| ![latched](renders/front_latched.png) | ![released](renders/front_released.png) |

| Assembly | Mechanism |
|---|---|
| ![iso](renders/iso_latched.png) | ![mechanism](renders/iso_mechanism.png) |

| Whole box | Side view |
|---|---|
| ![box](renders/box_iso.png) | ![box front](renders/box_front.png) |

## Files

| File | What it is |
|---|---|
| `params.py` | Every dimension, in one place |
| `step_export.py` | Editable STEP of the whole receiver: `out/step/scotch_receiver_assembly.step` (nested assembly, every part a named solid) and `out/step/parts/*.step` (each made part on its own, in assembly coordinates). See "Editing in CAD" below |
| `latch_model.py` | CadQuery model. `python3 latch_model.py` writes `out/` (STEP assembly and print-ready STLs of every printed part: catch plates and sleeves, pawl, housing) and the renders |
| `BOM.md` | Parts list for one unit: printed parts with print settings, hardware, electronics, tape |
| `anim.py` | Looping animation of attach, release, reattach (`renders/latch_cycle.gif` and `.mp4`) |
| `render.py` | Headless renderer (numpy z-buffer, no OpenGL) |
| `housing.py` | The PETG tub, front cover and back lid, with insert holes, pins, hook slot, dogbone tab and the antenna's shelf, chimney and cap. `python3 housing.py` exports their STLs |
| `electronics.py` | Envelopes of the board, battery, boost, capacitor, SMA bulkhead and the 54 mm antenna. `python3 electronics.py` prints the box size and the antenna's clearances |
| `analysis.py` | Loads, release force, tape strength and drive energy. `python3 analysis.py` prints the tables below and draws the charts |

Setup: `pip install cadquery matplotlib numpy pillow`.

This is a concept model to check proportions and kinematics, not a manufacturing drawing. Clearances, spring seats, the cover fixings and the box are left out.

## Sear stage (2026-12-21)

![sear stage](renders/sear_stage.png)

Cal chose to add the sear and keep the small JF-0530B-class solenoid, rather than fit a bigger one. That is the Adafruit 412; on 2026-12-22 its real size first put it in a pod below the box, and then the latch was stood on its end so the box hangs symmetrically (see the notes at the top). The sear's trip arm moved up beside the roller then; the numbers below are for that layout.

**Why the earlier "0.46 N" was wrong.** A sear only cuts the solenoid's work if the line load opens the pawl by itself once the sear lets go. In v3 the pawl leaned 3° the other way: the load pressed it *into* the notch. A sear on that pawl would still have had to lift it against the load, so the solenoid would have needed several newtons anyway. The old figure multiplied two lock-friction terms and missed this.

**What changed:**

- **Notch face tilted 22°.** The face on each catch plate now leans so the load pushes the pawl out of the notch (the pawl leans 15.7° the opening way at the contact). The pawl's tip bears at a defined nose, three quarters of the way up the face, with 3° of relief behind it. Without the nose, the contact point would wander along the face with tolerance and the lean would change by about 14°.
- **The sear.** A 3 mm stainless lever on its own 3 mm pin, right of the pawl tail. A 4 mm stainless ball bearing on its upper arm sits on a ledge cut into the square end of the pawl tail. The ledge leans 2° past neutral, so the load presses the sear onto its stop (a small block on the tub). It holds on its own, and vibration can't walk it off.
- **Fire.** The plunger pushes a nub under the sear's trip arm, 8.5 mm from the sear pivot. After 0.3 mm of free travel it lifts the arm. At 1.24 mm the sear has turned 6.8°, and the roller rolls over the corner of the ledge. The load then opens the pawl, the tail pushes the sear aside (to about 19°), and the hook opens as before.
- **Solenoid** moved under the sear's trip arm. Its stroke is cut to 1.7 mm by a spacer on the plunger, so it works where it is strong.
- **Re-arm.** Push the hook shut and the pawl drops into the notch. With no load, the pawl spring takes the pawl about 0.6° past its loaded seat. That drops the ledge 0.2 mm under the roller, so the sear spring clicks the sear back over the tail.
- **Twin pawls** are now coupled by a 3 mm dowel (the old drive pin is gone), and the **top-right front-cover screw** moved to the bottom right to make room for the sear's swing. The sear pin's front end sits in a pillar inside the cover.

| At 300 N line load | |
|---|---|
| Pawl contact at the notch (both pawls) | 94 N |
| Load on the sear roller | 14 N |
| Trip moment on the sear | 11 N·mm (13 N·mm if the pawl tip bears at the rim edge, the worst case) |
| **Solenoid force needed**, at the first push (1.4 mm gap) | **1.3 N** with the sear pin greased, 1.6 N dry. 3.3 N if the bearing is swapped for a plain roller |
| Available from the Adafruit 412 at 12 V | 1.6 N: not enough on its own |
| **Available on the receiver board's 19.7 V, 1000 µF dump** | **4.4 N: 3.3× (2.7× dry)** |
| Highest line load it can release on the dump | about 1.1 kN (0.9 kN dry) |
| Solenoid stroke | 1.7 mm rest gap: 0.3 mm free, the sear trips at 1.24 mm, stop at 1.7 mm |
| Manual lever pull at the tab | about 2 N, including the magnet. The sear trips after 3.4° of the lever's 8° |
| Box | the latch stands on its end since 2026-12-22 (see the notes at the top) |

**Trade-offs, and what to watch on the bench:**

- **The load opens the pawl, not the solenoid or the lever.** After the trip, the pawl opens only while friction at the notch face stays under about 0.26, and the line load is above about 9 N (16 N at friction 0.2) against the light 3 N·mm pawl spring. Cargo hooks work the same way. With hard stainless and a dry-film lube (PTFE or MoS2), friction should sit around 0.1 to 0.15. Bare 316 on 316 can gall well above 0.26, so don't skip the lube (see the BOM's note on steel).
- **No positive drive any more.** In v3, the solenoid and the lever pushed the pawl out. Now, if ice or grit jammed the pawl, neither would force it. That's accepted for the margin it buys, as on cargo hooks. The last resort is still to cut the soft shackles.
- **Check the re-arm.** If the sear doesn't click back over the tail (grit, a weak spring), the pawl opens as soon as load comes on. The latch switch reads the catch, so it can't see this. Until there's a sensor on the sear, check the sear is set before loading. A Hall sensor on the sear is the better choice for the custom board.
- **If the bench margin comes out short:** grease the sear pin, lengthen the trip arm (move the solenoid left, which costs stroke), or fit a solenoid with more force at 1.5 mm. Raising the dump voltage is limited by the 25 V capacitor.

## Manual release (backup if the solenoid can't fire)

![manual release](renders/manual_release_front.png)

If the solenoid, board or battery fails, someone rolls out to the receiver and pulls the red lever on the front cover. Its tab is low on the left as the box hangs; **pull it sideways, toward the middle of the box** (in the latch's own drawing frame that is "down"). Since the sear stage (2026-12-21) the lever trips the sear, exactly as the plunger does, and the line load opens the pawl and the hook.

- The lever is 2 mm 420 stainless. It turns on the pawl pin, which runs right through the cover and is held by an e-clip. A 3 mm trip pin, pressed into the lever's short arm, comes down through an arc slot in the cover and sits just under a 2 mm dowel standing forward from the sear. Pulling the tab lifts the dowel and turns the sear.
- **Hand force** at the finger tab, 26 mm from the pivot: about 2 N at a 300 N line load, including the magnet. The sear trips after 3.4° of pull, and the pocket allows 8°.
- **No accidental release:** the lever sits flush in a pocket (0.2 mm below the cover face), so webbing slides over it. The tab is at the end of the lever, with a finger scoop under it. It only moves one way. A 5 × 1 mm magnet under the lever holds it flush. Because the pull is now light, the magnet is most of what holds it. If it feels too easy on the bench, use a 6 × 2 mm magnet. With no load, a trip does nothing: the pawl stays shut and the sear clicks back when you let go. The tab has a 3.2 mm hole, so you can add a short pull cord if gloves make the scoop awkward.
- The lever no longer drives the pawl itself, so it can't force a jammed pawl (see the trade-offs above). Last resort, if the hook or pawl is jammed: cut the soft shackles. They're the only part that has to be sacrificed.

## Pawl engagement (2026-12-21)

(Earlier the same day as the sear stage. The notch face has since been tilted, the solenoid no longer drives the pawl, and the steel note is in the BOM.)

Cal looked at the 3D model and said there wasn't enough engagement to hold. Cal was right, and it was worse than it looked: the pawls were cut clear of the whole catch rim, so the tip sat *on* the rim with no engagement at all. That was a modelling error dating from the twin-plate redesign. Now:

- **The tip drops into the notch.** The pawl is cut clear of the catch's real outline (0.15 mm), so the tip fills the notch and bears on its radial face. The back of the tip is trimmed so that it clears the rim once the pawl has turned the release angle.
- **Deeper notch: 2.5 mm** (was 1.8). The pawl turns 16.9° to release. The tail is now 18 mm (was 20), so the solenoid stroke stays at 5.2 mm, inside its 5.5 mm.
- **Twin pawls.** A second pawl on the front catch plate means both plates are held, not just the rear one. It sits on the same pawl pin, and a dowel through both pawls makes them turn together.
- **Stainless load path.** The catch plates and both pawls are laser-cut from 3 mm 316, the same order as the hook, with DXFs in `out/`. A printed notch edge rounds over under the pawl tip, and an 8 mm roller on a printed plate is far past ASA's strength.

| At the notch | Before | Now |
|---|---|---|
| Engagement depth | 0 in the model (1.8 mm intended) | 2.5 mm |
| Plates held | rear only | both |
| Bearing area | 5.4 mm² (as intended) | 2 × 2.35 × 3 ≈ 14 mm² |
| Bearing stress at 300 N line load (85 N at the notch) | 16 MPa on ASA | 6 MPa on stainless |
| At 1 kN (284 N at the notch) | 53 MPa: crushes ASA | 20 MPa: fine for 316 |

The roller in the catch slot was already fully engaged: the slot wraps the whole 8 mm roller, and the roller runs the full 3 mm through each plate. But the contact stress at 300 N was about 70 MPa on ASA, which was another reason to move the plates to steel.

## Assembly

Everything goes in along one axis, from the front, into the tub. The springs are wound against fixed parts of the tub, so the cover goes on with no spring fighting you. The only exception is the catch spring, which is wound through the cover after the cover is on.

![springs](renders/springs_anchors.png)

1. **Inserts:** heat-set the 12 M3 inserts (6 in the front bosses, 6 in the back bosses).
2. **Pins:** press the catch pin (4 × 36, into the boss behind the bulkhead), pawl pin (3 × 28, e-clip groove facing out), hook pin (4 × 30) and sear pin (3 × 26) into their blind holes in the bulkhead. The holes stop 0.5 mm short of the back face, so the pins can't walk out the back. Use a printed jig or the front cover (with no screws in) to hold the pins square while you press.
3. **Solenoid and latch switch:** energise the Adafruit 412 on 12 V and measure the gap between its brass cap and the frame. Cut the stroke spacer to that gap minus 1.7 mm (about 3.7 mm) and slip it onto the rod under the cap. Drop the solenoid into its pocket in the bulkhead, cap toward the sear, with the ear plate at the back so the frame and both ears sit in the pocket. Stick a 0.5 mm silicone or foam pad on its front plate (the cover's pad clamps it). Fit the switch. Feed both wire pairs through the 3 mm pass-through into the electronics bay.
4. **Catch, rear half:** put the rear catch plate on the catch pin. Put the hub sleeve over the pin and the spacer sleeve and 3 × 18 dowel in the plate's spacer hole.
5. **Pawl:** slide the rear pawl onto the pawl pin and drop the coupling dowel into its second hole. Then fit the pawl spring: moving leg resting on the top edge of the pawl tail, fixed leg pointing up. Swing the fixed leg round the post with a pick so it rests against the right-hand side of the post.
6. **Hook:** fit the roller halves on the tail pin, either side of the hook. Lower the hook onto its pin so the rear roller half drops into the rear plate's slot (catch in the latched position). Then fit the hook spring on the hook pin: moving leg on top of the tail, fixed leg wound round onto the side of the screw boss up and right of the pivot (in the drawings; it is the boss on the left wall as the box hangs) with a pick.
7. **Catch, front half:** fit the front catch plate over the pin, sleeve and spacer dowel, with its slot over the front roller half. Then slide the front pawl onto the pawl pin and the coupling dowel, level with the front plate.
8. **Sear:** press the 1.5 × 6 axle (hanging back) and the 2 × 11 sear dowel (standing forward) into the sear. Slide the brass spacer and then the bearing onto the axle. With the pawl latched, lower the sear onto its pin so the bearing drops onto the ledge at the end of the pawl tail and the sear's ear sits under the stop block. Fit the sear spring on the sear pin in front of the sear: moving leg into the sear's hole, fixed leg swung round onto the top of the stop block.
9. **Latch it:** push the hook closed by hand until the pawl clicks into the notch and the sear clicks over the tail. Push the plunger up with a pick: the sear should trip. With no load the pawl stays in, so lift the pawl tail to open the hook, then re-latch. Leave it latched: the pawl holds the catch still while you wind the catch spring.
10. **Front cover:** push the magnet into its pocket (a drop of CA). Drop the catch spring into the pocket on the inside of the cover, moving leg pointing back. Fit the cover: the sear pin goes into the pillar, the moving leg into the hole in the front plate, and the fixed leg comes out at the free (clockwise) end of the arc slot. The pad inside the cover presses the solenoid into its pocket. Fit the 6 countersunk M3 screws.
11. **Wind the catch spring:** with pliers, push the fixed leg anticlockwise along the slot (about 57°) and let it spring outward into the bay at the end. To service it, lift it back out of the bay.
12. **Manual lever:** press the trip pin into the lever (flush with its outer face). Feed the trip pin through the arc slot so it sits under the sear dowel, seat the lever on the pawl pin, and fit the e-clip. Pull the lever: the sear should trip. Re-latch.
13. **Electronics bay:** fit the board and battery. Screw the back lid on with 6 M3 screws.

**Magnets: where they're worth it.** The lever detent magnet is the only one in the model. It does a job nothing else does cheaply: it holds the lever flush when there's no load. One more is worth considering when the custom board is laid out. A 3 × 2 mm magnet in the rear catch plate and a low-power Hall switch (DRV5032 class, under 1 µA) on the board, right behind the 4 mm bulkhead, would replace the microswitch. That gets rid of the switch's wires through the bulkhead and its moving lever in the wet bay. The magnet is about 6 mm from the board through the bulkhead, so check the field strength before committing. Magnets as push-fit fasteners for the covers aren't worth it: the screws and inserts already hold the covers, and the box must not come open in a fall.

## Editing in CAD (STEP)

`python3 step_export.py` writes:

- **`out/step/scotch_receiver_assembly.step`**: the whole receiver, latched, as a nested assembly. Fusion, SolidWorks, Onshape and FreeCAD open it as components:
  - `housing`: tub, front_cover, back_lid (PETG)
  - `latch`: hook, hook_tail_roller, catch_plate_rear, catch_plate_front, catch_hub_sleeve, catch_spacer_sleeve, pawl, pawl_front, pawl_coupling_dowel_3x18.5, sear, sear_roller_bearing_681X_1.5x4x2, sear_roller_pin_1.5x6, sear_roller_spacer, sear_dowel_2x11, manual_release_lever, manual_trip_pin_3x11, the Adafruit 412 solenoid (frame, coil, armature and cap), solenoid_stroke_spacer, microswitch and lever, the four torsion springs with their legs
  - `fasteners`: pin_catch_4x36, pin_pawl_3x28_eclip, pin_hook_4x30, pin_sear_3x26, the lever's detent magnet, twelve M3 heat-set inserts
  - `electronics`: envelopes for the Heltec V4, LiPo, boost board and capacitor (the custom board will replace these), and the SMA bulkhead, nut and the 54 mm antenna inside
  - `highline_reference`: the two soft shackles and webbing, for fit only
- **`out/step/parts/<name>.step`**: each part you make (housing, hook, roller, catch plates and sleeves, pawls, sear, manual lever) on its own, in the same coordinates as the assembly. A part edited in CAD drops straight back into place.

Coordinates are mm, as the box hangs: +X right, +Y up (tab at the top, highline below), +Z out of the front cover. The hook pivot is at (-21, 0) and the catch pivot 21 mm above it. (The Python model's own "core" frame is the same turned 90° clockwise about the hook pivot, with the catch pivot at the origin.) The pose is latched: hook closed, catch at 0°.

STEP carries solids only, not CadQuery's feature history. In CAD, edit by direct modelling (push/pull faces, Fusion's "Press Pull", SolidWorks "Move Face") or rebuild a part over the imported body. To change a dimension at its source, edit `params.py` and run `python3 step_export.py` again.

## How it works

![latch cycle](renders/latch_cycle.gif)

The animation shows the current design: attach, release by radio, reattach, and release with the manual lever, with a close-up of the sear. The numbered steps below describe the earlier TESA-toggle version and are kept for reference; the [Sear stage](#sear-stage-2026-12-21) section describes the current release.

1. **Arm by hand:** push the tape toggle up through the mouth in the bottom of the box. The toggle is longer than the catch is wide, and its ends ride in a fixed vertical **throat**: a 2.2 mm deep slot in the bulkhead and a matching one in the front cover. It can only move straight up and down. It drives the catch round about 58° (clockwise in the front view) until the pawl drops into the notch. The latch switch closes.
2. **Hold:** the toggle is trapped where the throat crosses the catch's slot: it can't go down the throat unless the catch turns, and it can't slide out along the catch slot because the throat walls stop it. The line load pulls the bar down and tries to turn the catch back (counter-clockwise). The pawl is a short strut bearing on a radial face of the notch. The strut leans 3° past neutral, so the load presses the pawl *into* the notch. Vibration or shock load can't shake it open. Holding needs no current.
3. **Fire:** the solenoid stands beside the catch and pushes the pawl tail up about 5.2 mm. The tip lifts 2.9 mm, clear of the 2.5 mm notch, the load (helped by the catch spring when the load is small) spins the catch open, and the toggle and loop drop out with the webbing. The switch opens, which confirms the release.

The lever ratios do the work:

- When latched, the toggle sits level with the catch pivot, 8 mm to the side of it, so the catch slot is square to the throat (like a car door latch) and the lower horn, which reaches out to a 15 mm radius (the rest of the catch is 13 mm), wraps fully under the toggle with about 2.5 mm to spare. The load acts on an 8 mm lever. In general the effective lever is r²/x, because the throat guides the toggle (an earlier version put the toggle 5.5 mm below the pivot, where that came to 11 mm, and before that the README wrongly said 5 mm). The pawl holds the catch 13 mm out, so it sees **0.62 ×** the line load.
- The pawl tip is 10 mm from its pivot, and the solenoid pushes 20 mm out, a 2 × gain on the solenoid.

## 1. Loads on one Scotch

The assumptions: main and backup webbing both hang from the Scotch at 35 g/m each, and the Scotches split the gap into equal bays. Dynamic factor ×2 (carabiners rolling, jerks while hauling). Wind on both webbings broadside, Cd 1.2.

| Gap | Scotches | Spacing | Static | ×2 dynamic | Wind 5 m/s | Wind 10 m/s |
|---|---|---|---|---|---|---|
| 200 m | 5 | 33 m | 23 N | 46 N | 30 N | 120 N |
| 500 m | 10 | 45 m | 31 N | 62 N | 41 N | 164 N |
| 1000 m | 10 | 91 m | 62 N | 125 N | 82 N | 327 N |
| 1000 m | 5 | 167 m | 114 N | 229 N | 150 N | 600 N |
| 1000 m | 50 | 20 m | 13 N | 27 N | 18 N | 71 N |

![loads](renders/loads.png)

**Design targets used below: release cleanly at 300 N, hold 1000 N.** That covers the worst case (1000 m with only 5 Scotches) at ×2 dynamic. Two things to know:

- **Wind dominates long bays.** At 10 m/s the 167 m bay sees 600 N sideways. More Scotches on long gaps is the cheapest fix: 10 on 1000 m halves every number.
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

| Design | Solenoid stroke | Needed at 300 N | Available at 12 V | Available, 20 V dump | Max release, 12 V | Max release, 20 V |
|---|---|---|---|---|---|---|
| A: cabinet lock as bought (estimated) | 4.0 mm | 62 N | 0.76 N | 2.1 N | 0 | 3 N |
| B: this model, sliding pawl (μ 0.15, β 3°) | 5.2 mm | 10.6 N | 0.54 N | 1.5 N | 0 | 15 N |
| C: B + roller on the pawl tip (μ 0.02) | 5.2 mm | 4.4 N | 0.54 N | 1.5 N | 0 | 43 N |
| D: B + 3-ring stage, 1:15 | 5.2 mm | 1.6 N | 0.54 N | 1.5 N | 0 | 231 N |
| **E: sear stage (this model), bearing roller, sear pin greased** | **1.4 mm** | **1.33 N** | **1.62 N** | **4.37 N** | **378 N** | **1128 N** |
| E: same, sear pin dry | 1.4 mm | 1.59 N | 1.62 N | 4.37 N | 307 N | 917 N |
| E: fallback, plain roller on a dry pin | 1.4 mm | 3.26 N | 1.62 N | 4.37 N | 137 N | 409 N |

(A to D updated 2026-12-21 for the hook, the 2.5 mm notch and the 18 mm pawl tail: the direct drive needs a 5.2 mm stroke because the deeper notch needs the pawl to turn 16.9°. E is the sear stage as modelled on 2026-12-21; its stroke is the gap at the first push, after 0.3 mm of free travel. E's available force was updated on 2026-12-22 to the maker's 0.5 N at 4 mm (it was 0.5 N at 5.5 mm, from a shop listing). A to D still use the old curve. E was updated again for the symmetric layout's 8.5 mm trip arm (it was 6.7 mm). The "20 V dump" column is the receiver board's 19.7 V. An earlier version of this table gave E as 0.46 N at a 1.5 mm stroke: that was wrong, see the sear stage section.)

![release force](renders/release_force.png)

What the numbers say:

- **An off-the-shelf cabinet lock will stall under load.** It releases a couple of kg at most. That matches how those locks behave when a door is pushed against them.
- **Driving the pawl directly with the small solenoid doesn't work.** Even with good geometry and a roller (C), it needs 4.4 N at a 5.2 mm stroke, and this solenoid only gives about 1.5 N there when overdriven. An earlier version of this README assumed 5 N at 5 mm, which was too optimistic.
- **Done: the sear stage (E).** The solenoid now only trips a sear, over a short stroke where it is strong, and the load opens the pawl. It needs 1.3 N at 300 N (1.6 N with a dry sear pin). The receiver board's 19.7 V dump gives about 4.4 N with the Adafruit 412, a 2.7 to 3.3× margin. At a plain 12 V it gives 1.6 N, which isn't enough, so **keep the boost and the dump**. The ball-bearing roller matters: a plain roller roughly doubles the force needed.
- **A 3-ring stage (D)** would also work, but it puts more parts on the highline side. The sear does the same job inside the box.
- Don't set the pawl or sear angle β to zero or negative to save force. With zero or negative β, tolerance or wear can let the load push them open by themselves.
- **Keep springs light.** The sear spring (about 2 N·mm) adds 0.3 N at the plunger. The pawl spring (about 3 N·mm) sets the lowest line load at which the pawl still opens after the trip, about 9 N.

Measure the real solenoid force at a 1.4 mm gap, at 12 V and on the 19.7 V dump (a kitchen scale and a feeler gauge will do), before trusting any of this.

## 3. The TESA loop

Datasheet values: [tesa 4590](https://www.tesa.com/en/industry/tesa-4590.html) is 105 µm thick with 250 N/cm tensile strength. [tesa 4591](https://www.tesa.com/en/industry/tesa-4591.html) is 115 µm, 250 N/cm, with 4 % elongation at break. Both have glass filament in a PET film. **At 12 mm wide that is 300 N per ply.**

| Full turns round toggle and webbing | Plies in tension | Raw strength | After ×0.35 knockdown | Safety factor on 300 N |
|---|---|---|---|---|
| 3 | 6 | 1800 N | 630 N | 2.1 |
| 4 | 8 | 2400 N | 840 N | 2.8 |
| **5** | 10 | 3000 N | **1050 N** | **3.5** |
| 6 | 12 | 3600 N | 1260 N | 4.2 |

Going from 20 mm to 12 mm tape keeps the same strength with 5 turns instead of 3. Each Scotch's loop takes about 0.6 m of tape.

The 0.35 knockdown is an assumption that lumps together bends, creep at the overlap, abrasion, UV and ageing. Break-test a few loops (a ratchet strap and a luggage scale will do) and replace it with real data.

**Bending is what kills glass filament.** The fibres break at about 4 % strain. Strain in one ply bent to radius R is about t / 2R:

| Bent round | Strain | Verdict |
|---|---|---|
| 8 mm rolled-tape toggle (R 4) | 1.3 % | fine |
| Edge of one webbing (R ≈ 1) | 5.2 % | **filaments crack while you wrap it** |
| Edge of main + backup stacked (R ≈ 2) | 2.6 % | marginal |
| A fold or crease | very large | **filaments snap** |

That leads to these rules:

- **Never let the loop go into the catch as a bare fold.** The toggle keeps the tape's radius at 4 mm, and the catch plates only touch the toggle's bare ends outside the tape. The toggle spans 15.5 mm between plate centres, so it does have to resist bending: about 23 MPa at 300 N and 77 MPa at 1 kN on an 8 mm roll. Roll it across the tape (short lengths, so the glass filaments run along the toggle) to make it stiff. If a rolled toggle bends on the bench, a 4 mm carbon or glass-fibre rod as the toggle core is the fallback, but that would leave a non-tape part on the line.

Why not a single thin plate like the photo: it grabs a rigid steel bar there. With a soft tape strike, one plate bears on a narrow slice in the middle of the toggle. The toggle bends round the plate edge and the tape folds there.
- **Wind the loop as a continuous coil**, at least 5 full turns of 12 mm tape round the toggle and the webbing, finishing with a 50 mm overlap. Load is then carried by the filaments, not the adhesive. Adhesive alone creeps under constant load, and it won't stick well to dirty nylon or polyester anyway.
- **Pad the webbing edges** (a strip of rubber or a folded layer of tape under the wrap), or wrap main and backup together, so the tape never turns round a 1 mm edge.
- Keep the legs short and flat (laminated to each other) so they can't flop and crease in the wind.

**What's left on the line:** only the loop and its toggle, both tape. They come off when the dogbones are collected, or they can stay on as a marker.

- **Tape on the catch:** tape sliding on plastic catch plates has more friction than steel (μ about 0.3 to 0.4). The load still opens the catch, with about 2× margin (5 mm arm against about 2.6 mm of friction arm), and the catch spring helps. Polish the slot, or line it with a strip of PTFE tape.
- **Webbing edges:** the bend table above still applies. Pad the edges, or wrap main and backup together.

## 4. Solenoid drive and battery

Two workable options on a single Li-ion cell:

| | 12 V coil, boost + capacitor (recommended) | 5 V coil straight off the cell |
|---|---|---|
| Circuit | Small boost converter (TPS61040 class) charges 1000 µF / 25 V to 20 V. A logic-level MOSFET dumps it into the coil. Flyback diode across the coil | MOSFET plus flyback diode, with 1000 µF or more on the battery rail by the driver |
| Peak current | 0.5 A from the capacitor into the 40 Ω coil. The cell only sees the slow recharge | 0.74 A from the cell (5 V coil of about 5 Ω) |
| Force | About 2.8× rated in the first ~20 ms (overdrive: force scales with current squared; τ = 40 ms) | About 55 % of rated (3.7 V into a 5 V coil) |
| Energy per fire | 0.20 J, about 0.02 mAh | About 0.02 mAh per 100 ms |
| Notes | Fully charged once the cap is full; the coil can't overheat because the cap empties | Simpler, but the cell sag can brown out the ESP32 |

Either way, the battery cost of a release is negligible. A 1500 mAh cell could fire about 4000 times on 5 % of its charge. The week-long battery budget is set by the radio, not the latch.

The boost option fits the arm/fire protocol in [PR 2](https://github.com/calhockey/scotch-release-system/pull/2):

- **ARM** turns the boost converter on and charges the capacitor (a couple of seconds).
- **FIRE** pulses `RELEASE_OUT` (GPIO6) into the MOSFET.
- **Disarm or timeout** turns the boost off, so nothing draws current while holding.

## Whole box: electronics, antenna, battery

`electronics.py` places envelopes of the parts round the latch:

| Part | Size (mm) | Source |
|---|---|---|
| Heltec WiFi LoRa 32 V4 | 51.7 × 25.4 × 10.7 | [heltec.org](https://heltec.org/project/wifi-lora-32-v4/) |
| 1S LiPo, about 1500 mAh (803450 size) | 50 × 34 × 8 | design doc estimates about 975 mAh a week with the LNA bypassed |
| Taoglas TI.08.C.0111 868/915 MHz stub, SMA male | 54.5 ± 3 long, 7 ± 1 dia | Taoglas drawing |
| Taoglas CAB.011 pigtail, U.FL to SMA female rear-mount bulkhead | 8 hex × 3.4, 11.4 thread, crimp and heat-shrink 17 ± 5 behind the hex | Taoglas drawing |
| Boost converter, MOSFET, diode | about 15 × 11 × 3 board | TPS61040 class |
| Adafruit 412 solenoid (TAU0730TM-14), across the top of the wet bay | frame 14 × 29.7 × 17, 52 long with cap and tail | maker's drawing |
| 1000 µF 25 V capacitor | 10 dia × 16 | typical |

Layout, with the box hanging from the dogbone:

- The latch is at the front, standing on its end (2026-12-22): hook pivot at the bottom, catch above it, the Adafruit 412 lying across the top. The hook's jaw hangs out through the floor, under the middle of the box.
- The Heltec stands behind the latch's base plate, 5 mm back to clear the catch pin's rear boss, with the capacitor and boost board beside it in the same layer. Its USB-C faces down through the floor.
- The LiPo stands at the back.
- The antenna stands upright in the strip beside the board and battery, on a shelf inside the tub; its top stands in a chimney on the top face under a domed cap (see the note at the top).

**Result: 65 wide × 74 tall × 55 deep outside, with 2 mm walls, plus the tab, the jaw and the antenna's dome.** The depth is the biggest dimension: 27 mm latch stack, 5 mm for the catch boss, 11 mm Heltec, 8 mm battery, and walls.

The stub is rated with no ground plane (39 % efficient, about 3 dB down on the whip it replaced). With the whip, the 5 km link budget had about 17 dB of margin on flat ground; inside the box the stub should still reach a few km (see the note at the top) but needs a bench check.

Further ways to shrink it:

| Change | Saves |
|---|---|
| Custom board with a 10 mm hole round the catch boss (`SETBACK = 0`) | 5 mm of depth |
| Heltec without the OLED, or a custom board (about 35 × 25 × 4) | about 6 mm more |
| 5 V coil straight off the cell, if the sear's margin allows. No boost converter | the cap and boost board |

## Housing (PETG)

The catch return spring is a small torsion spring (6 mm OD, 0.5 mm wire) round the catch pin, in a 2.2 mm pocket in the inside face of the front cover, clear of the throat. An 8 mm boss, 5 mm proud of the cover, keeps the catch pin's blind hole 8.5 mm deep; the spring's wound leg comes out of its slot beside the boss.

`housing.py` builds three printed parts, held together with M3 screws into brass heat-set inserts:

| Part | What it does | Fixings |
|---|---|---|
| **Tub** | Walls, floor with the slot the hook swings in and the keeper, the solenoid's pocket in the bulkhead, the dogbone tab (20 mm wide, 10 mm thick, 10 mm hole, 6 mm root fillets), the antenna's shelf and chimney, the USB-C charging port, and the 4 mm **bulkhead** that the latch is built on (it is the latch base plate), with the catch pin's 5 mm boss behind it | M3 heat-set inserts: 6 for the front cover, 6 for the back lid |
| **Front cover** (4 mm) | Closes the latch bay, carries the front ends of the catch, hook, pawl and sear pins, and clamps the solenoid with a pad on its inside | 6 × M3 × 10 countersunk |
| **Back lid** (2.5 mm) | Closes the electronics bay. No gasket | 6 × M3 × 8 |
| **Antenna cap** | 15 mm dome that closes the antenna's chimney | Pushed in, held by a dab of silicone or glue |

![exploded](renders/housing_exploded.png)

![front open](renders/housing_front_open.png)

**Inside:**
- The catch turns on a **4 mm hardened steel dowel**, the pawl and sear on 3 mm ones, the hook on 4 mm. Each dowel sits in a blind hole in the bulkhead and another in the front cover, so the cover traps them. Only the pawl pin needs an e-clip, for the manual lever.
- The solenoid's back plate and both ears sit in a 1.8 mm pocket in the bulkhead, and the cover's pad clamps its front plate. The latch switch is glued or screwed beside the catch.
- The Heltec, cap and boost board sit on standoffs on the back of the bulkhead, with the Heltec pushed against the floor (the left wall in the drawings) for the USB-C port. The LiPo goes behind them in a foam pad, under the back lid.

**Water:** the box isn't waterproof and doesn't need to be (Cal, 2026-12-23).
- The latch bay is open at the bottom (the hook's slot). There is a second small hole in the floor at the other end.
- Everything electronic is behind the bulkhead, under the back lid. Nothing is sealed.
- The antenna's chimney is closed by its cap. The SMA bulkhead is inside the box, on its shelf.
- The solenoid and switch wires go through one 3 mm hole in the bulkhead.
- **Charging:** the Heltec sits against the floor so its USB-C port lines up with a slot in it, facing down. The Heltec charges the LiPo from any USB-C charger or power bank.

![usb](renders/housing_usb.png)

**Print orientation:** print the tub standing on its back opening. Then every layer is a slice across the box's depth, and the hanging load (top to bottom) runs along the layers, not across them. PETG is weakest between layers. The tab's back slope and the antenna's chimney need no support (the shelf prints as a wall); the bulkhead and the catch pin's rear boss under it need the same support as before. Print the covers flat. 5 perimeters and 40 % infill or more round the pins and the tab.

**Load path:** shackles → hook → hook pin (about 1.1× the load) and tail roller (0.46×, sideways) → catch plates → catch pin, pawl and pawl pin → bulkhead and front cover → tub walls → tab → dogbone.

### Strength in PETG

Bearing stress where each pin presses on the printed housing, and the tab's mean stress, in MPa. Per newton of line load the hook pin carries 1.10 N (0.54 N before the latch stood on its end), the catch pin 0.77 N and the pawl pin 0.27 N. `python3 analysis.py` prints this table (section 5).

| Where | 160 N (100 m spacing, ×2) | 300 N (release target) | 1 kN (hold) |
|---|---|---|---|
| Hook pin (4 mm) in the bulkhead boss | 2.7 | 5.0 | **16.7** |
| Hook pin (4 mm) in the front cover, 7 mm (5 mm boss) | 2.4 | 4.5 | 15.0 |
| Catch pin (4 mm) in the bulkhead and rear boss, 8.5 mm | 1.9 | 3.5 | 11.7 |
| Catch pin (4 mm) in the front cover boss, 5.8 mm | 2.6 | 4.9 | **16.2** |
| Pawl pin (3 mm) in the bulkhead | 2.2 | 4.2 | 14.0 |
| Dogbone tab across the hole, and the crown in shear | 1.7 | 3.1 | 10.4 |

PETG takes about 40 MPa in bearing for a short pull and about 12 MPa held for days (creep, and less in hot sun). So the housing is comfortable at the release load and at the section's weight, and holds 1 kN for a short spike. For 1 kN held for hours, the hook pin's bulkhead boss, the cover's catch boss and the pawl pin are the first places to creep. The tab's hole edge sees about 2.5× its mean stress, about 26 MPa at 1 kN. Before the 4 mm catch pin, the catch pin was 40 to 43 MPa at 1 kN.

If more is needed later, a 1.5 mm stainless strap on the outside of the front cover, through the catch and pawl pins and up to the tab, puts the load in metal and leaves the PETG only locating.

The model has been checked for interference between every pair of parts (latch, electronics, housing, pins). Re-checked on 2026-12-22 for the symmetric layout (latch on its end, solenoid clamped in its pocket), before that for the Adafruit 412 in its pod, after the tab, 4 mm catch pin and SMA turret (the antenna inside was checked against everything near it: no overlaps), and on 2026-12-21 for the sear stage: latched; fired with the plunger at its stop; the manual lever pulled; the pawl opening in steps to 16.9°; the hook swinging open in steps to 48°; and the re-arm, with the pawl coming home. All clear. Past 48.5° the jaw's back meets the end of its slot, which is the hook's stop. The one contact is meant: at the instant of the trip, the roller rolling over the ledge corner needs the pawl to close about 0.2° (lifting the load a hair). That's the sear's 2° lock, and the hook and catch have room to close that far. The only overlaps left are parts inside their own assembly, like the coil and armature inside the solenoid frame, the inserts melted into their holes, and the shackle bundle resting on the jaw.

Hardware per Scotch: see [BOM.md](BOM.md).

## 5. Firmware hooks

- **Latch switch input.** On the Scotch, GPIO4 (the remote's arm switch pin) is free. Wire it to GND with a pull-up. Closed means latched.
  - On ARM, refuse or warn if the switch reads open ("not loaded").
  - The switch reads the catch, not the sear, so it can't tell whether the sear has clicked back over after a re-latch. A Hall sensor on the sear would, and is worth adding on the custom board.
  - After FIRE, stop the pulse as soon as the switch opens, and report RELEASED. If it is still closed at the end of the pulse, report STUCK, and optionally retry once after the capacitor recharges.
- **Boost enable.** This needs one more free header pin, still to be chosen. It is off by default and on only while ARMED.
- **Pulse length.** The current 200 ms pulse is fine for the test LED. With the capacitor, most of the energy is delivered in the first 100 ms, so ending the pulse when the switch opens is the better rule.

## Next steps on the bench

1. Measure the solenoid's force at a 1.4 mm gap, at 12 V and on the 19.7 V capacitor dump. Check the plunger's 0.3 mm free travel with a feeler gauge.
2. Cut the catch plates, pawls and sear (316 with a dry-film lube is fine for this). Hang weights from the hook and find: the stall load of the solenoid trip, the lowest load at which the pawl still opens after a trip, and that the sear clicks back over every time you re-latch. Repeat with the notch faces wet and gritty.
3. Break-test TESA loops with rolled-tape toggles: 2, 3 and 4 turns round a webbing pair. Check that the toggle doesn't crush, bend or pull through between the catch plates.
4. Measure the dogbone load on a real rig, before and after tensioning the mainline.
