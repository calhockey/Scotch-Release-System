# Receiver latch: design history

Notes on earlier versions, kept for the reasoning. **The latest version of this latch and its known faults are in [`README.md`](solenoid-latch.md). It is now the fallback for the [pull-out pin](../../mechanical/pull-pin/README.md).** Numbers here are as written at the time. In particular, the 3.3× solenoid margin and 1.1 kN release load below were corrected on 2026-12-22 to about 2.3× and 700 N (1.3 to 1.4× and 410 to 420 N in the worst case). How the steel parts would be made is no longer decided: since 2026-12-23 it's 3D print or AliExpress only. The release target was 300 N until 2026-12-23, when Cal raised it to 400 N.

"Scotch" means a receiver. "The notes at the top" and "the top note" mean the first notes on this page.

## Version notes, newest first

**The low-load release (2026-12-23).** Cal pointed out that the highline is already tensioned at the release, so it stays up and the curtain line drops with little tension. The receiver moved from the three rings to a plain [pull-out pin](../../mechanical/pull-pin/README.md), and the 400 N release target was given up with that choice. It still applies to the numbers in this folder.

**Now the fallback (2026-12-23).** Cal decided to redesign the receiver's board and box around a [three-ring release](three-ring-release.md) with a servo, and dropped the home tests of the carbon and PETG hooks. The model stays as it was after the inspection fixes below.

**Inspection fixes and the custom board (2026-12-23).** The box is now drawn round the custom receiver board; the Heltec, separate capacitor and boost board are gone from it. Outside size unchanged.

- **Board:** outline, holes and parts read from the KiCad file. Two M2 standoffs, a peg, a USB opening with a relief to the back rim, and two LED light pipes in the back lid. The battery is held on the lid.
- **Re-arm:** 0.40 mm of clearance under the pawl tip (was 0.15). Opening the notch floor alone did nothing, because the tip then landed on the rim just outside the notch after 0.7°. The tip is trimmed there too, and the pawl now drops about 2.2° before it touches (was about 0.7°). The locking face, nose and lean are the same. In the tolerance simulation at 0.2 mm of print error, failures to re-arm went from about 25 % to 1.3 %.
- **Keeper:** the finger passes each side of the hook's tip, so the closed jaw has no gap.
- **Latch switch:** two slotted holes. The lobe moved from 150° to 130° round the catch and the switch sits at 122°, so at nominal it closes about 3° before the catch is home.
- **Smaller:** 0.1 mm of clearance per side on three cover pin holes, a C-shaped stroke clip, a 5 mm wire hole.
- **Not changed:** the sear's lock angle and ledge, and the hook. Both wait for the home tests.

**Not waterproof (2026-12-23).** Cal: "not sure when waterproofing came in to this, not relevant, drop the gasket". Removed the back lid's gasket groove and cord, the USB-C dust-plug recess and plug, and the silicone that sealed the wire pass-through and the antenna cap. The cap is now held by a dab of silicone or glue. The bulkhead, the blind pin holes and the solenoid's pad stay because they do other jobs.

**Antenna inside (2026-12-22).** Cal called the 198 mm whip huge and chose the 54 mm stub, kept inside as far as it goes: "I don't want anything to have the chance of being snagged". The receiver now uses a **Taoglas TI.08.C.0111** (54.5 × 7 mm, 868/915 MHz, SMA male; [datasheet](../../hardware/Scotch/reference/TI.08.C.0111_Taoglas_antenna_datasheet.pdf)). The transmitter kept its whip until 2026-12-23, when it moved to the same stub.

- **Where:** standing upright in the free strip beside the board and battery (the right side as it hangs), 10 to 11 mm from the board, the battery and the solenoid's frame. It stays vertical, like the transmitter's whip, so the polarisation matches.
- **Why the top pokes out:** the CAB.011 pigtail's bulkhead (8 mm hex, 11.4 mm thread) and its stiff crimp and heat-shrink tail (17 ± 5 mm) sit in line with the antenna, so the stack is about 84 mm, and the box is 70 mm tall inside. The bulkhead sits in a printed **shelf** inside the tub with its tail hanging down to 4 mm above the floor. The antenna's top 15 mm stands in a 15 mm **chimney** on the top face, beside the tab, closed by a printed **domed cap**. The dome is 18.6 mm above the top face (the tab is 17), smooth, with nothing to hook. Cal chose this over a 15 mm taller box or a flat flex antenna.
- **Assembly:** lid off, push the bulkhead up through the shelf's D-hole from below, washer and nut on top. Drop the antenna in through the chimney from outside (its 8 mm hex passes the 10 mm bore), start it by hand through the open back, and nip it with an 8 mm spanner. Plug the U.FL into the board (the E22's socket is at about (-12, 9) in latch coordinates, about 41 mm from the bottom of the strip, so the 95 mm coax has about 25 mm spare: tuck the slack against the bulkhead, away from the 10.2 mm tall capacitor C19 at (-27.5, 12.3)). Keep the solenoid, switch and battery wires out of the antenna's strip, short and against the bulkhead. Push the cap into the chimney over a bead of silicone: that seals the dry bay and holds the cap (cut it to swap the antenna). The cap's bore clears an antenna up to 3 mm over length.
- **Range:** the stub is about 3 dB down on the whip in free space (39 % vs 80 % efficient). Inside the box, beside the battery and board, it will lose more, probably 3 to 10 dB. On the flat-ground link budget that is roughly 3.5 to 5 km with 10 dB spare, plenty for today's 1 to 2 km lines. **Check it on the bench:** two Heltecs, compare the RSSI with the stub in the printed box against the stub in free air at the same spot.
- Gone: the SMA turret, the outside O-ring and the 198 mm whip.

**Hangs symmetrically (2026-12-22).** Cal didn't like the solenoid pod and asked for a box that hangs symmetrically from the curtain line. The latch now stands on its end inside the box: the hook pivot is at the bottom, the catch above it, and the Adafruit 412 lies across the top. The dogbone tab is straight above the shackles' seat in the jaw, and the box is symmetric about that line. ![box](../../mechanical/latch/renders/box_iso.png)

- **Box: 65 wide × 74 tall × 55 deep**, plus the tab and the jaw. The pod is gone. Same 4 mm bulkhead, 2 mm PETG walls, same depth.
- **The hook is now an L.** Its tail points up into the catch and its jaw hangs below the pivot, with the same jaw, keeper and shackle seat. The leverage is the same (the load sits 6 mm from the pivot, the roller 13 mm out), so the catch, pawl and sear carry the same loads as before. What changes is the hook pin: the roller now pushes square to the line load instead of against it, so **the hook pin takes about 1.1× the line load** (0.54× before). It is now a 4 × 30 dowel and its front end sits in a 5 mm boss on the cover (was 2 mm), so PETG bearing is 15 to 17 MPa at 1 kN, the same as the catch pin.
- **Release:** the hook opens clockwise as before. The roller leaves the catch at 45° and the jaw's back stops against the end of its slot at about 48° (it was 46°, with no real stop). As it opens, the jaw passes out through the bottom-left corner of the box, as it did before.
- **Sear and solenoid:** the sear's trip arm moved up beside its roller, so the solenoid sits 10.5 mm further along its axis and fits inside the box. The plunger now pushes 8.5 mm from the sear pivot (it was 6.7 mm), so **at 300 N it needs 1.3 N (1.6 N with a dry sear pin): a 3.3× margin on the 19.7 V dump (2.7× dry)**, and it can release about 1.1 kN (0.9 kN dry). The sear trips 1.24 mm into the 1.7 mm stroke. The sear's dowel for the manual lever is now 2 mm.
- **Solenoid mounting, no screws.** The ears are on the back plate now (on the front they would hit the catch). The back plate and both ears sit in a 1.8 mm pocket in the bulkhead, shaped to them, so the solenoid can't move sideways or along its axis. A pad on the inside of the front cover presses on its front plate. The pad stops 0.3 mm short: fill that with a 0.5 mm silicone or foam pad. The M2.5 ear screws are gone. **Hold the real part against the print to check which side each ear is on.**
- **Manual lever:** the same lever, but as the box hangs its tab is low on the left and you pull it sideways, toward the middle of the box. About 2 N at 300 N; it trips after 3.4° of its 8°.
- **Screws:** 6 M3 in the front cover and 6 in the back lid, clear of the hook's swing, the sear's swing and the lever's pocket. The back lid keeps the four bosses that the receiver board's corner notches clear. The drain is in the floor at the far end from the hook slot.
- **Electronics are unchanged relative to the latch**, so the receiver board's outline is unchanged. As the box hangs, the board stands on its end with **USB-C facing down** through the floor: charge it off the line and keep the dust plug in. The dry bay has about 21 mm of empty space beside the board's end (on the right as it hangs), if the board ever needs to grow (the antenna now stands in it; see the note above).
- **Model coordinates:** the Python model works in "core" coordinates, the old drawing frame (catch pivot at the origin). Renders, STEP files and the 3D viewer show the box hanging. See `params.py`.

**Adafruit 412 (2026-12-22).** Cal chose the real Adafruit 412 (Chaocheng TAU0730TM-14: [drawing](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_drawing.pdf), [spec](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_datasheet.pdf)) over smaller solenoids, nitinol wire and a gearmotor, keeping the one sear stage. Its frame is 29.7 × 17 × 14 mm, and 52 mm long with its push cap and armature tail. It first went in a pod below the right half of the box, which the symmetric layout above replaced the same day.

- **Stroke spacer.** A 4.6 mm tube with a 3.4 mm bore on the rod, under the cap, stops the return stroke 1.7 mm short of closed, where the solenoid is strong (left alone it rests 4.9 mm out). Cut it to the cap-to-frame gap measured with the coil energised, minus 1.7 mm: about 3.7 mm. Print it in PETG or cut it from brass tube.
- **Force, from the maker's numbers.** 0.5 N at 4 mm and 5 N closed give 1.6 N at the 1.4 mm first push on 12 V, and **4.4 N on the receiver board's 19.7 V dump**. These are for a 20 °C coil: at 60 °C the coil's resistance is about 15 % higher and it loses roughly a quarter of its force.

**Tab, catch pin and antenna (2026-12-22).** Cal will print the housing in **PETG**, so the strength numbers are PETG again.

- **Dogbone tab:** the full-depth lug is now a tab 20 mm wide and 10 mm thick with a 10 mm hole, rounded 2 mm where the rope bends, for a spliced eye or a girth hitch in 12-strand HMPE. It sits on the hook's plane, over the jaw, so the box hangs plumb under load. Since the symmetric layout it is also over the box's middle. Empty (after a release) the box leans about 5° sideways and 20 to 25° back, because the battery and board sit behind the hook's plane (estimate from the model, with the whip it had then). Its back slopes at 45° into the top wall, so it prints without support. About 10 MPa in the tab at 1 kN. ![tab](../../mechanical/latch/renders/dogbone_tab.png)
- **Catch pin 4 mm** (was 3 mm): a 4 × 36 dowel in a 9 mm boss that stands 5 mm behind the bulkhead, and in an 8 mm boss 5 mm proud of the front cover (was 2 mm). PETG bearing at 1 kN is about 12 MPa in the bulkhead and 16 MPa in the cover, down from 40 to 43 MPa. See [Strength in PETG](solenoid-latch.md#strength-in-petg).
- **The Heltec build is 5 mm deeper.** The Heltec has no room for a hole round the rear boss, so the board, battery and back lid sit 5 mm further back (`electronics.SETBACK`). A custom receiver board with a 10 mm hole round the boss can sit at `SETBACK = 0` and get the 5 mm back.
- **External whip antenna** (replaced by the stub inside, see the top note): the internal helical is gone. A Taoglas TI.92.2113 915 MHz whip (198 mm, hinged, no ground plane needed) screws onto a Taoglas CAB.011 pigtail (U.FL to SMA female rear-mount bulkhead, 95 mm of 1.13 coax). The bulkhead sits in a 15 mm turret on the top face, at the back, behind the tab. (Since the symmetric layout the solenoid's steel frame lies across the top inside the box, about 18 mm in front of the bulkhead's body with the bulkhead between them, so steel is closer to the whip's base than the 32 mm before. Check the match with the real box.) The hole is 6.5 mm with a D-flat 5.8 mm across, in a 3 mm cap. A nitrile O-ring goes under the nut outside. The bulkhead's shape behind the panel is an envelope until the real part is measured; check the thread leaves at least 4 mm for the whip's nut.

**Sear stage (2026-12-21).** The solenoid no longer drives the pawl. It trips a small **sear** that holds the pawl's tail on a 4 mm ball-bearing roller, and the line load then opens the pawl. The catch's notch face is tilted 22° to make that happen. The manual lever trips the same sear. At 300 N the solenoid needs **1.3 N over a 1.7 mm stroke** (1.6 N if the sear pin runs dry; 1.7 and 2.0 N before the symmetric layout lengthened the trip arm). With the real Adafruit 412, the receiver board's 19.7 V dump gives about 4.4 N, a 2.7 to 3.3× margin. See [Sear stage](solenoid-latch.md#sear-stage-2026-12-21).

**Changes since this model (2026-12-20).** The enclosure is printed in **PETG** (Cal, 2026-12-22; ASA was considered). Not carbon-filled, so the radio isn't screened. The electronics are moving from the Heltec V4 to a custom board (ESP32-S3-WROOM-1 + E22-900M22S, see [`hardware/Scotch/`](../../hardware/Scotch/README.md)), which saves some depth; the box envelope below still assumes the Heltec. During development the Scotch unit is called the **receiver**.

**Current design (2026-12-13): hook jaw.** Following Cal's sketch, the release no longer uses a TESA tape loop. A 5 mm stainless hook pivots on a 4 mm pin in the box. Its jaw hangs below the box and, with a fixed keeper, closes round the two double-wrapped 3 mm soft shackles that already join two highline sections every 50 to 100 m. The hook's tail carries an 8 mm roller where the tape toggle used to be, and the same rotary catch, pawl and solenoid hold it. Nothing is added to the highline.

- **Load path:** the line load sits 6 mm right of the hook pivot and the tail roller is 13 mm out, so the roller pushes on the catch with 0.46× the load. The catch's 8 mm lever and 13 mm pawl radius take that down to **0.28× the line load at the pawl** (0.62× with the tape loop).
- **Release:** the line load turns the hook clockwise as soon as the catch lets go. The roller leaves the catch after 45° of hook travel and the hook stops at about 48°.
- **Angular jaw (no cup):** the jaw is a top bar, a back wall and a flat floor with a square end. Latched, the floor rises 8° toward the mouth so the shackles settle against the back wall (6 mm from the pivot). Open, it tips 38° the other way, so there is no hollow for the shackles to stay in. Dyneema slides on stainless at well under 15°, so they leave once the hook has swung about 20°. Edges are rounded 0.8 mm.
- **Attach:** with the jaw open, offer the shackles into its mouth and push up. That swings the hook shut, the roller turns the catch and the pawl clicks in.
- **Solenoid margin with the sear (E):** see the sear stage section. The 0.45 N figure quoted here earlier was wrong.
- **Box:** 65 wide × 74 tall × 55 deep with the Heltec since the symmetric layout (2026-12-22), plus the tab (over the jaw, so the box hangs plumb), the jaw and the antenna's dome.

The sections below on the TESA loop and the throat describe the previous design and are kept for reference. `analysis.py`'s solenoid table uses the hook lever chain.

## Pawl engagement (2026-12-21)

(Earlier the same day as the sear stage. The notch face has since been tilted, the solenoid no longer drives the pawl, and the steel note is in the BOM.)

Cal looked at the 3D model and said there wasn't enough engagement to hold. Cal was right, and it was worse than it looked: the pawls were cut clear of the whole catch rim, so the tip sat *on* the rim with no engagement at all. That was a modelling error dating from the twin-plate redesign. Now:

- **The tip drops into the notch.** The pawl is cut clear of the catch's real outline (0.15 mm), so the tip fills the notch and bears on its radial face. The back of the tip is trimmed so that it clears the rim once the pawl has turned the release angle.
- **Deeper notch: 2.5 mm** (was 1.8). The pawl turns 16.9° to release. The tail is now 18 mm (was 20), so the solenoid stroke stays at 5.2 mm, inside its 5.5 mm.
- **Twin pawls.** A second pawl on the front catch plate means both plates are held, not just the rear one. It sits on the same pawl pin, and a dowel through both pawls makes them turn together.
- **Stainless load path.** The catch plates and both pawls became 3 mm 316 stainless, like the hook. A printed notch edge rounds over under the pawl tip, and an 8 mm roller on a printed plate is far past ASA's strength.

| At the notch | Before | Now |
|---|---|---|
| Engagement depth | 0 in the model (1.8 mm intended) | 2.5 mm |
| Plates held | rear only | both |
| Bearing area | 5.4 mm² (as intended) | 2 × 2.35 × 3 ≈ 14 mm² |
| Bearing stress at 300 N line load (85 N at the notch) | 16 MPa on ASA | 6 MPa on stainless |
| At 1 kN (284 N at the notch) | 53 MPa: crushes ASA | 20 MPa: fine for 316 |

The roller in the catch slot was already fully engaged: the slot wraps the whole 8 mm roller, and the roller runs the full 3 mm through each plate. But the contact stress at 300 N was about 70 MPa on ASA, which was another reason to move the plates to steel.

## The tape-loop version (before 2026-12-13)

A concept model and first-pass engineering numbers for the Scotch release, based on a cabinet-style electric lock: a spring-loaded rotary catch, held shut by a pawl, tripped by a short solenoid pulse. It holds with no power (fail-secure) and only uses the battery to release.

The strike is **tape only**. A loop of **TESA filament tape, 12 mm wide**, is wound 5 times round the highline webbing. At its top end it wraps an 8 mm toggle of tightly rolled TESA, 20 mm long, so a bare 4 mm end sticks out each side of the tape. The catch is two 3 mm plates with the cabinet-lock profile, joined by a hub round the pin and one spacer pin. The plates sit just outside the tape and grip the toggle's bare ends, so they never touch the tape. After release, only tape is left on the highline.

The mechanism plate is **57 × 39 mm**, and the stack is 27 mm deep including the 4 mm PETG bulkhead and cover. The earlier stirrup version was 78 × 70 mm.

**The whole Scotch box comes out at 65 wide × 74 tall × 55 deep**, plus the dogbone tab, the jaw and the antenna's dome, with the Heltec V4, a 1500 mAh LiPo, the boost converter and a 1000 µF capacitor (see [Whole box](solenoid-latch.md#whole-box-electronics-antenna-battery)). The previous version, with 20 mm tape, a 69 mm flexible antenna and 3000 mAh, was 72 × 76 × 45 mm (about 245 cm³).

### How it worked

1. **Arm by hand:** push the tape toggle up through the mouth in the bottom of the box. The toggle is longer than the catch is wide, and its ends ride in a fixed vertical **throat**: a 2.2 mm deep slot in the bulkhead and a matching one in the front cover. It can only move straight up and down. It drives the catch round about 58° (clockwise in the front view) until the pawl drops into the notch. The latch switch closes.
2. **Hold:** the toggle is trapped where the throat crosses the catch's slot: it can't go down the throat unless the catch turns, and it can't slide out along the catch slot because the throat walls stop it. The line load pulls the bar down and tries to turn the catch back (counter-clockwise). The pawl is a short strut bearing on a radial face of the notch. The strut leans 3° past neutral, so the load presses the pawl *into* the notch. Vibration or shock load can't shake it open. Holding needs no current.
3. **Fire:** the solenoid stands beside the catch and pushes the pawl tail up about 5.2 mm. The tip lifts 2.9 mm, clear of the 2.5 mm notch, the load (helped by the catch spring when the load is small) spins the catch open, and the toggle and loop drop out with the webbing. The switch opens, which confirms the release.

The lever ratios do the work:

- When latched, the toggle sits level with the catch pivot, 8 mm to the side of it, so the catch slot is square to the throat (like a car door latch) and the lower horn, which reaches out to a 15 mm radius (the rest of the catch is 13 mm), wraps fully under the toggle with about 2.5 mm to spare. The load acts on an 8 mm lever. In general the effective lever is r²/x, because the throat guides the toggle (an earlier version put the toggle 5.5 mm below the pivot, where that came to 11 mm, and before that the README wrongly said 5 mm). The pawl holds the catch 13 mm out, so it sees **0.62 ×** the line load.
- The pawl tip is 10 mm from its pivot, and the solenoid pushes 20 mm out, a 2 × gain on the solenoid.

### The TESA loop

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
