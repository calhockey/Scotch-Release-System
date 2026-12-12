# Scotch latch: solenoid-tripped rotary catch holding a TESA tape loop

A concept model and first-pass engineering numbers for the Scotch release, based on a cabinet-style electric lock: a spring-loaded rotary catch, held shut by a pawl, tripped by a short solenoid pulse. It holds with no power (fail-secure) and only uses the battery to release.

The strike is **tape only**. A loop of **TESA filament tape, 20 mm wide**, is wound round the highline webbing. At its top end it wraps a 7 mm toggle of tightly rolled TESA. The catch is a 22 mm wide drum, so it cradles the toggle and loop across the full tape width. After release, only tape is left on the highline.

The mechanism plate is **57 × 39 mm**, and the stack is 28 mm deep (set by the 22 mm drum). The earlier stirrup version was 78 × 70 mm. From the plate top to the bottom of the loop is about 54 mm.

For the whole box, the latch is no longer the biggest part. The Heltec V4 board (about 51 × 25 mm) and the battery set the outline, so the latch can sit beside them in a box about 60 × 45 × 30 mm. A flat LiPo pouch would keep it that small; an 18650 cell would add length. The thin web between the catch slot and the 3 mm pivot shaft (about 1.5 mm) is the first thing to beef up when this goes to metal.

| Latched | Released |
|---|---|
| ![latched](renders/front_latched.png) | ![released](renders/front_released.png) |

| Assembly | Mechanism |
|---|---|
| ![iso](renders/iso_latched.png) | ![mechanism](renders/iso_mechanism.png) |

## Files

| File | What it is |
|---|---|
| `params.py` | Every dimension, in one place |
| `latch_model.py` | CadQuery model. `python3 latch_model.py` writes `out/` (STEP assembly and STLs of the catch, pawl and base plate) and the renders |
| `render.py` | Headless renderer (numpy z-buffer, no OpenGL) |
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

The pawl drags on the notch face as it lifts, and that friction scales with the load. The solenoid force needed is:

```
pawl load  N   = F_line × ratio × a / r_c
solenoid   F_s = N × r_p × (μ + tan β) / r_s + pawl spring
```

| Design | Pawl load at 300 N | Solenoid force at 300 N | Max release with a 5 N solenoid | Max release, overdriven (~14 N) |
|---|---|---|---|---|
| A: cabinet lock as bought (estimated) | 300 N | 62 N | 17 N | 61 N |
| **B: this model, sliding pawl** (μ 0.15, β 3°) | 115 N | 12.7 N | 103 N | 331 N |
| **C: B + roller on the pawl tip** (μ 0.02) | 115 N | 5.2 N | 287 N | 926 N |
| D: B + 3-ring stage, 1:15 | 8 N | 1.8 N | 1540 N | 4970 N |

![release force](renders/release_force.png)

What the numbers say:

- **An off-the-shelf cabinet lock will stall under load.** It releases a couple of kg at most. That matches how those locks behave when a door is pushed against them. Use one to learn the mechanism, but not on the line.
- **Geometry gives about 5× for free** (design B). On its own that still needs overdrive at 300 N.
- **A roller on the pawl tip is the cheapest big win** (design C): a 3 mm hardened dowel or an MR63 bearing riding on the notch face. With it, a small 12 V solenoid releases just under 300 N without overdrive, and about 900 N (3× margin) when overdriven. **Recommended baseline: C, overdriven.** The compact layout costs about 10 % of force compared with the bigger first version; a 22 mm pawl tail would win it back for 2 mm more width.
- **A 3-ring stage (D)** makes the latch nearly load-independent, but it adds parts and height that hang on the highline side. Keep it in reserve in case bench tests of C stall or the measured loads are higher.
- Don't set the pawl angle β to zero or negative to save force. With zero or negative β, tolerance or wear can let the load push the pawl open by itself.

Solenoid assumption: a JF-0530B-class open-frame push/pull unit, 12 V at about 1 A, used as a push. It is listed at 5 N at 10 mm stroke; the model uses 5 N at the 4.4 mm stroke this geometry needs. Measure the real force at 5 mm on a scale before trusting any of the above.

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
| Peak current | 1.67 A from the capacitor. The cell only sees the slow recharge | 0.74 A from the cell |
| Force | About 2.8× rated in the first ~20 ms (overdrive: force scales with current squared) | About 55 % of rated (3.7 V into a 5 V coil) |
| Energy per fire | 0.44 J, about 0.04 mAh | About 0.02 mAh per 100 ms |
| Notes | Fully charged once the cap is full; the coil can't overheat because the cap empties | Simpler, but the cell sag can brown out the ESP32 |

Either way, the battery cost of a release is negligible. A 3000 mAh cell could fire about 3600 times on 5 % of its charge. The week-long battery budget is set by the radio, not the latch.

The boost option fits the arm/fire protocol in [PR 2](https://github.com/calhockey/scotch-release-system/pull/2):

- **ARM** turns the boost converter on and charges the capacitor (under 1 s).
- **FIRE** pulses `RELEASE_OUT` (GPIO6) into the MOSFET.
- **Disarm or timeout** turns the boost off, so nothing draws current while holding.

## 5. Firmware hooks

- **Latch switch input.** On the Scotch, GPIO4 (the remote's arm switch pin) is free. Wire it to GND with a pull-up. Closed means latched.
  - On ARM, refuse or warn if the switch reads open ("not loaded").
  - After FIRE, stop the pulse as soon as the switch opens, and report RELEASED. If it is still closed at the end of the pulse, report STUCK, and optionally retry once after the capacitor recharges.
- **Boost enable.** This needs one more free header pin, still to be chosen. It is off by default and on only while ARMED.
- **Pulse length.** The current 200 ms pulse is fine for the test LED. With the capacitor, the useful energy is gone in about 50 ms, so ending the pulse when the switch opens is the better rule.

## Next steps on the bench

1. Measure the solenoid's pull force at a 5 mm stroke, at 12 V and with a 20 V capacitor dump.
2. Print the catch, pawl and plate (PETG or nylon is fine for a test; the production parts should be steel or hardened at the notch and the pawl tip). Hang weights from a tape loop and find the stall load, with and without a roller on the pawl tip.
3. Break-test TESA loops with rolled-tape toggles: 2, 3 and 4 turns round a webbing pair. Check that the toggle doesn't crush or pull through the drum slot.
4. Measure the dogbone load on a real rig, before and after tensioning the mainline.
