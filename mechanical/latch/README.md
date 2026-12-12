# Scotch latch: solenoid-tripped rotary catch holding a TESA tape loop

A concept model and first-pass engineering numbers for the Scotch release, based on a cabinet-style electric lock: a spring-loaded rotary catch, held shut by a pawl, tripped by a short solenoid pulse. It holds with no power (fail-secure) and only uses the battery to release.

The strike is **tape only**. A loop of **TESA filament tape, 20 mm wide**, is wound round the highline webbing. At its top end it wraps a 7 mm toggle of tightly rolled TESA. The catch is a 22 mm wide drum, so it cradles the toggle and loop across the full tape width. After release, only tape is left on the highline.

The mechanism plate is **57 × 39 mm**, and the stack is 28 mm deep (set by the 22 mm drum). The earlier stirrup version was 78 × 70 mm. From the plate top to the bottom of the loop is about 54 mm.

**The whole Scotch box comes out at about 72 × 76 × 45 mm** once the Heltec V4, a 3000 mAh LiPo, the 915 MHz flexible PCB antenna, the boost converter and the capacitor are in it (see [Whole box](#whole-box-electronics-antenna-battery)). The 69 mm antenna, stood vertically, sets the height. The battery, behind the latch and board, sets the depth.

| Latched | Released |
|---|---|
| ![latched](renders/front_latched.png) | ![released](renders/front_released.png) |

| Assembly | Mechanism |
|---|---|
| ![iso](renders/iso_latched.png) | ![mechanism](renders/iso_mechanism.png) |

| Whole box | Box layout |
|---|---|
| ![box](renders/box_iso.png) | ![box front](renders/box_front.png) |

## Files

| File | What it is |
|---|---|
| `params.py` | Every dimension, in one place |
| `latch_model.py` | CadQuery model. `python3 latch_model.py` writes `out/` (STEP assembly and STLs of the catch, pawl and base plate) and the renders |
| `render.py` | Headless renderer (numpy z-buffer, no OpenGL) |
| `electronics.py` | Envelopes of the board, battery, antenna, boost and capacitor, and the enclosure. `python3 electronics.py` prints the box size and antenna clearances |
| `analysis.py` | Loads, release force, tape strength and drive energy. `python3 analysis.py` prints the tables below and draws the charts |

Setup: `pip install cadquery matplotlib numpy pillow`.

This is a concept model to check proportions and kinematics, not a manufacturing drawing. Clearances, spring seats, the cover fixings and the box are left out.

## How it works

1. **Arm by hand:** push the tape toggle up through the mouth in the bottom of the box. It drives the catch round about 20° (clockwise in the front view) until the pawl drops into the notch. The latch switch closes.
2. **Hold:** the line load pulls the bar down and tries to turn the catch back (counter-clockwise). The pawl is a short strut bearing on a radial face of the notch. The strut leans 3° past neutral, so the load presses the pawl *into* the notch. Vibration or shock load can't shake it open. Holding needs no current.
3. **Fire:** the solenoid stands beside the catch and pushes the pawl tail up about 4.4 mm. The tip lifts 2.2 mm clear of the 1.8 mm notch, the load (helped by the catch spring when the load is small) spins the catch open, and the toggle and loop drop out with the webbing. The switch opens, which confirms the release.

The lever ratios do the work:

- The load acts 5 mm from the catch pivot, and the pawl holds it 13 mm out, so the pawl only sees **0.38 ×** the line load. In the cabinet lock in the photo the two radii look about equal (1 ×).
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

**The solenoid.** The model uses a JF-0530B-class open-frame push/pull solenoid. [Adafruit 412](https://core-electronics.com.au/small-push-pull-solenoid.html) is one, and Core Electronics stocks it in Australia. It's 12 V, 40 Ω (0.3 A), 30 mm long, 39 g, with a 5.5 mm stroke. I picked it because it's the same small solenoid family as the cabinet lock in the photo, it's cheap and easy to get, it can push or pull, and it fits beside the catch.

**The catch with small solenoids** is that their force depends heavily on stroke. The ADA412 gives **0.5 N at full 5.5 mm stroke** and 5 N only when nearly closed. The model fits a curve through those two points:

```
F(gap) = 5 N × (2.54 / (gap + 2.54))²     at 12 V, ×2.8 with a 20 V capacitor dump
```

Release friction peaks right at the start of the stroke, when the gap is widest, so that is the force that counts.

The force needed at the pawl, and through an optional sear, is:

```
pawl load      N   = F_line × ratio × a / r_c
at pawl tail   F_t = N × r_p × (μ + tan β) / r_s + pawl spring
with a sear    F_s = F_t × lever × (μ_s + tan β_s) + sear spring
```

| Design | Solenoid stroke | Needed at 300 N | Available at 12 V | Available, 20 V dump | Max release, 12 V | Max release, 20 V |
|---|---|---|---|---|---|---|
| A: cabinet lock as bought (estimated) | 4.0 mm | 62 N | 0.76 N | 2.1 N | 0 | 3 N |
| B: this model, sliding pawl (μ 0.15, β 3°) | 4.4 mm | 12.7 N | 0.67 N | 1.9 N | 0 | 22 N |
| C: B + roller on the pawl tip (μ 0.02) | 4.4 mm | 5.2 N | 0.67 N | 1.9 N | 0 | 62 N |
| D: B + 3-ring stage, 1:15 | 4.4 mm | 1.8 N | 0.67 N | 1.9 N | 0 | 334 N |
| **E: C + sear stage in the box** | **1.5 mm** | **0.49 N** | **2.0 N** | **5.5 N** | **> 3 kN** | **> 10 kN** |

![release force](renders/release_force.png)

What the numbers say:

- **An off-the-shelf cabinet lock will stall under load.** It releases a couple of kg at most. That matches how those locks behave when a door is pushed against them.
- **Driving the pawl directly with the small solenoid doesn't work.** Even with good geometry and a roller (C), it needs 5 N at a 4.4 mm stroke, and this solenoid only gives about 2 N there when overdriven. An earlier version of this README assumed 5 N at 5 mm, which was too optimistic.
- **Recommended: add a sear (E).** A small second lever inside the box holds the pawl tail on a roller, and the solenoid only has to flick the sear with a short 1.5 mm stroke, where it is strong. That needs 0.5 N, and the solenoid gives 2 N at 12 V (4× margin) and about 5.5 N overdriven. The tape loop then sets the release limit, not the solenoid. The sear adds about one 15 mm lever and fits in the same box. The model doesn't show it yet.
- With E, the margin is big enough that a **5 V version of the coil, run straight off the cell**, may do. That would remove the boost converter and make the box smaller. Worth a bench test.
- **A 3-ring stage (D)** would also work, but it puts more parts on the highline side. The sear does the same job inside the box.
- Don't set the pawl or sear angle β to zero or negative to save force. With zero or negative β, tolerance or wear can let the load push them open by themselves.
- **Keep springs light.** With a direct drive, the 1 N pawl spring alone is more than the solenoid gives at 4.4 mm. With the sear, the solenoid only works against a 0.3 N sear spring.

Measure the real solenoid force at 1.5 mm and 4.4 mm (a kitchen scale and a feeler gauge will do) before trusting any of this.

## 3. The TESA loop

Datasheet values: [tesa 4590](https://www.tesa.com/en/industry/tesa-4590.html) is 105 µm thick with 250 N/cm tensile strength. [tesa 4591](https://www.tesa.com/en/industry/tesa-4591.html) is 115 µm, 250 N/cm, with 4 % elongation at break. Both have glass filament in a PET film. **At 20 mm wide that is 500 N per ply.**

| Full turns round toggle and webbing | Plies in tension | Raw strength | After ×0.35 knockdown | Safety factor on 300 N |
|---|---|---|---|---|
| 1 | 2 | 1000 N | 350 N | 1.2 |
| 2 | 4 | 2000 N | 700 N | 2.3 |
| **3** | 6 | 3000 N | **1050 N** | **3.5** |
| 4 | 8 | 4000 N | 1400 N | 4.7 |

The 0.35 knockdown is an assumption that lumps together bends, creep at the overlap, abrasion, UV and ageing. Break-test a few loops (a ratchet strap and a luggage scale will do) and replace it with real data.

**Bending is what kills glass filament.** The fibres break at about 4 % strain. Strain in one ply bent to radius R is about t / 2R:

| Bent round | Strain | Verdict |
|---|---|---|
| 7 mm rolled-tape toggle (R 3.5) | 1.5 % | fine |
| Edge of one webbing (R ≈ 1) | 5.2 % | **filaments crack while you wrap it** |
| Edge of main + backup stacked (R ≈ 2) | 2.6 % | marginal |
| A fold or crease | very large | **filaments snap** |

That leads to these rules:

- **Never let the loop go into the catch as a bare fold.** The toggle keeps the radius at 3.5 mm, and the 22 mm drum supports it across the whole width. Because the drum carries the full width, the toggle never has to resist bending, so a tight roll of the same tape is enough. Bearing pressure on the drum is low: 2 MPa at 300 N and 6.6 MPa at 1000 N.
- **Wind the loop as a continuous coil**, at least 3 full turns round the toggle and the webbing, finishing with a 50 mm overlap. Load is then carried by the filaments, not the adhesive. Adhesive alone creeps under constant load, and it won't stick well to dirty nylon or polyester anyway.
- **Pad the webbing edges** (a strip of rubber or a folded layer of tape under the wrap), or wrap main and backup together, so the tape never turns round a 1 mm edge.
- Keep the legs short and flat (laminated to each other) so they can't flop and crease in the wind.

**What's left on the line:** only the loop and its toggle, both tape. They come off when the dogbones are collected, or they can stay on as a marker.

- **Tape on the catch:** tape sliding on a plastic drum has more friction than steel (μ about 0.3 to 0.4). The load still opens the catch, with about 2× margin (5 mm arm against about 2.6 mm of friction arm), and the catch spring helps. Polish the slot, or line it with a strip of PTFE tape.
- **Webbing edges:** the bend table above still applies. Pad the edges, or wrap main and backup together.

## 4. Solenoid drive and battery

Two workable options on a single Li-ion cell:

| | 12 V coil, boost + capacitor (recommended) | 5 V coil straight off the cell |
|---|---|---|
| Circuit | Small boost converter charges 2200 µF / 25 V to 20 V. A logic-level MOSFET dumps it into the coil. Flyback diode across the coil | MOSFET plus flyback diode, with 1000 µF or more on the battery rail by the driver |
| Peak current | 0.5 A from the capacitor into the 40 Ω coil. The cell only sees the slow recharge | 0.74 A from the cell (5 V coil of about 5 Ω) |
| Force | About 2.8× rated in the first ~50 ms (overdrive: force scales with current squared; τ = 88 ms) | About 55 % of rated (3.7 V into a 5 V coil) |
| Energy per fire | 0.44 J, about 0.04 mAh | About 0.02 mAh per 100 ms |
| Notes | Fully charged once the cap is full; the coil can't overheat because the cap empties | Simpler, but the cell sag can brown out the ESP32 |

Either way, the battery cost of a release is negligible. A 3000 mAh cell could fire about 3600 times on 5 % of its charge. The week-long battery budget is set by the radio, not the latch.

The boost option fits the arm/fire protocol in [PR 2](https://github.com/calhockey/scotch-release-system/pull/2):

- **ARM** turns the boost converter on and charges the capacitor (under 1 s).
- **FIRE** pulses `RELEASE_OUT` (GPIO6) into the MOSFET.
- **Disarm or timeout** turns the boost off, so nothing draws current while holding.

## Whole box: electronics, antenna, battery

`electronics.py` places envelopes of the parts round the latch:

| Part | Size (mm) | Source |
|---|---|---|
| Heltec WiFi LoRa 32 V4 | 51.7 × 25.4 × 10.7 | [heltec.org](https://heltec.org/project/wifi-lora-32-v4/) |
| 1S LiPo, about 3000 mAh | 60 × 50 × 10 (typical pouch) | design doc battery choice |
| 915 MHz flexible PCB antenna (Taoglas FXP895 class) | 69.3 × 20 × 0.2, 200 mm U.FL lead | [datasheet](https://cdn.sparkfun.com/assets/e/f/2/c/3/FXP895.07.0200C_WRL-28767.pdf) |
| Boost converter, MOSFET driver | about 22 × 17 × 4, 15 × 12 × 3 | typical modules |
| 2200 µF 25 V capacitor | 12.5 dia × 20 | typical |

Layout, with the box hanging from the dogbone:

- The latch sits at the bottom, so the tape loop exits through the floor.
- The Heltec board sits above the latch, with the capacitor and boost in front of it.
- The LiPo lies flat behind both.
- The antenna stands vertically on the inside of the left wall, in the front half of the box. Vertical matches a remote held upright; a horizontal antenna against a vertical remote can lose a lot of signal.

Antenna clearances in this layout: 9.5 mm to the battery, 11.5 mm to the board, about 50 mm to the solenoid. Keep 10 mm or more from metal (battery foil, coil, ground planes). Don't put the antenna on the battery or the solenoid side.

**Result: about 72 × 76 × 45 mm outside, with 2 mm walls.** Ways to shrink it:

| Change | Saves |
|---|---|
| Battery sized to the measured current. The design doc estimates about 975 mAh a week with the LNA bypassed, so a 1500 mAh pouch (about 8 × 40 × 50) gives margin | about 3 mm depth, and some width |
| 5 V coil straight off the cell, if the sear's margin allows. No boost converter, smaller capacitor | the cap and boost block |
| Heltec without the OLED | about 6 mm of board height (10.7 to about 5) |
| Shorter 915 MHz antenna (a chip or a smaller flexible antenna) | box height, at the cost of range; check against the 1000 m link budget |

## 5. Firmware hooks

- **Latch switch input.** On the Scotch, GPIO4 (the remote's arm switch pin) is free. Wire it to GND with a pull-up. Closed means latched.
  - On ARM, refuse or warn if the switch reads open ("not loaded").
  - After FIRE, stop the pulse as soon as the switch opens, and report RELEASED. If it is still closed at the end of the pulse, report STUCK, and optionally retry once after the capacitor recharges.
- **Boost enable.** This needs one more free header pin, still to be chosen. It is off by default and on only while ARMED.
- **Pulse length.** The current 200 ms pulse is fine for the test LED. With the capacitor, most of the energy is delivered in the first 100 ms, so ending the pulse when the switch opens is the better rule.

## Next steps on the bench

1. Measure the solenoid's force at a 1.5 mm and a 4.4 mm gap, at 12 V and with a 20 V capacitor dump. Also try a 5 V coil straight off the cell.
2. Print the catch, pawl and plate (PETG or nylon is fine for a test; the production parts should be steel or hardened at the notch and the pawl tip). Hang weights from a tape loop and find the stall load, with and without a roller on the pawl tip.
3. Break-test TESA loops with rolled-tape toggles: 2, 3 and 4 turns round a webbing pair. Check that the toggle doesn't crush or pull through the drum slot.
4. Measure the dogbone load on a real rig, before and after tensioning the mainline.
