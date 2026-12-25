# Pull-pin release for the receiver

> **In progress (2026-12-23).** Cal chose this plain pin over [earlier designs](../../docs/development-appendix/README.md). Nothing here has been built or tested, and every number is an estimate. **Don't hang anything over people on it.**

**Why a plain pin:** the release happens after the highline is tensioned. The highline holds itself up, and what drops is the curtain line, with little tension left in it. So the pin only has to let go of a light load, and only a slim cord eye has to come out through the soft shackle.

![The three positions: hauling out, before the release, and clipped for the derig](positions.jpg)

[![The released eye coming out through the soft shackle](slow-motion/pull-pin-release-still.jpg)](slow-motion/pull-pin-release-slow-motion.mp4)

- **[Slow-motion video](slow-motion/pull-pin-release-slow-motion.mp4)** (22 seconds, works on a phone). Drawn motion, not a simulation or a test.
- **[3D model](https://claude.ai/artifact/2fsEauhPJELpz3JSfRNfxh)**, with a drawn release and the reattach steps. It is drawn as for the haul, with the curtain line on top; the release scene turns it over. Set `released` to 2 to see the derig carabiner.
- **[Hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX)**, with a shopping list. Do this first.

## How it works

1. **Hauling out.** The curtain line is on top and the highline hangs below it, through the box. One 3 mm Dyneema cord does the holding. One end is fixed to a steel bar in the box. The other end is the strop: it goes through the soft shackle and back to the box, where its spliced eye sits on a 5 mm steel pin. A spring keeps the pin in, so it holds with no power.
2. **Tensioned.** The highline pulls tight and ends up on top. The slack curtain line now hangs below it, with each box **upside down** under its shackle. Cal confirmed this position on 2026-12-23.
3. **Release.** The servo pulls the pin 10 mm sideways. The box and curtain line start to fall and leave the eye behind. The strop runs out over the shackle and falls with the box. About 86 mm of cord slides over the shackle, once per release. The highline stays up, with nothing left on it.
4. **By hand.** Pull the red knob on the side of the box. It moves the same pin.

## Reattaching

**For the derig, use a carabiner** (Cal, 2026-12-23). Pass the strop's end eye through the shackle, then clip a 5 × 50 mm carabiner through the eye and round the strop's own long leg. That makes a noose on the shackle. It skips the pin, servo and battery, and the load goes straight up the cord to the top ring, not through the printed box. The highline then hangs about 55 mm further from the box than on the pin. The rigger carries the carabiners, so they add nothing to the box before a release.

> **A clipped box cannot release, by radio or by the knob.** Its pin can still be home, so it could look ready and even report FIRED. Take every carabiner off before relying on the release again.

**For the next release, put the eye back on the pin.** Pull the knob and turn it so that it rests on its post. Pass the eye through the shackle and into the slot, then turn the knob back. Look in the window to see that the pin goes right through the eye, then tug the strop.

After a radio release, send the servo home before threading the strop. The USB opening faces the highline, and there is only about 30 mm between them once the strop is on. With the knob resting on its post and the box switched on, plug a USB cable in, out and in again within 5 seconds, then wait for the red light to go out. This does nothing if the box is armed or its pin is home.

## What hanging upside down changes

- **Eye:** the slot opens towards the highline in both positions, so the pull on the eye is always out of the slot. But the eye no longer falls out by itself. The box has to drop away from it, so the least load is the weight of the box.
- **Strop and highline:** the box hangs about 30 mm below the highline. Nothing touches in the model, but a swinging box could now bump the webbing. In wind, or while the box turns over as the highline comes up, the strop could wrap round the webbing. The model can't show that, so it is in the hand test.
- **Antenna:** it points down, still upright, so its pattern round the line should be the same. The dome hangs beside the curtain line's loop, and may be the first thing to hit the ground.
- **Knob and window:** both still face out to the side. The pin end is nearest the highline, about 60 mm below it.
- **Strength:** the cord pulls on the pin and bar the same way in both positions.

## Loads

| Case | Load on one box |
|---|---|
| Normal release, by estimate | 9 to 14 N |
| Last box still on when all the others have let go | about 42 N on a 500 m line, 85 N on 1 km, 170 N on 2 km |
| Most the servo should release | about 165 N, or 75 N with a weak servo and a sticky pin |
| Holding target | 1,000 N |

The first two rows assume a 10 g/m curtain line and 0.4 kg for each box and biner. **It is not meant to release under a heavy load.** On long lines the last box could hold more than a weak servo can release, so test the servo before relying on it there.

**While the highline is hauled out**, each box carries half of the gap on each side of it, so the load depends on the gaps and not on the length of the line. This assumes main and backup webbing at 35 g/m each, jerks doubling the load, and wind from the side. Calculated, not measured:

| Gaps either side | Hanging still | With jerks (×2) | Still, in 10 m/s wind |
|---|---|---|---|
| 50 m and 50 m | 34 N | 69 N | 183 N |
| 50 m and 100 m | 52 N | 103 N | 275 N |
| 100 m and 100 m | 69 N | 137 N | 366 N |

## The box

65 × 74 × 54 mm, for the [receiver board](../../hardware/ReceiverServo/README.md). The end nearest the highline is stepped back so that the strop hangs clear.

| File | Print | Lay it on | Supports |
|---|---|---|---|
| `front.stl` | PETG, 5 walls, **solid** | as in the 3MF | yes |
| `shell.stl` | PETG, 4 walls, 25 % | as in the 3MF | yes |
| `cover.stl` | PETG, 4 walls, 30 % | as in the 3MF | none |
| `carrier.stl` | PETG, 5 walls, solid | as in the 3MF | yes |
| `knob.stl` | PETG, 5 walls, 40 % | as in the 3MF | none |
| `cap.stl` | PETG | as in the 3MF | none |

`pull-pin-receiver-box.3mf` has them all laid out (about 117 g of PETG plus supports). `pull-pin-receiver.step` is the whole assembly. The model's source is in `3d-builds-source/`.

**To buy:** MG90S servo; 5 mm stainless rod, cut to 73 mm, inner end rounded and polished, with a flat for the grub screw; 5 × 24 mm stainless dowel pin; two shaft collars, 5 mm bore, 10 mm outside, 6 mm wide; spring, 0.5 mm wire, 7 mm outside, 25 mm free; 4 × 2 mm N52 magnet; M3 × 28 (4) and M3 × 10 (4) screws; M3 grub screw; M3 and M2 brass inserts; three 2.5 mm nylon spacers; a 5 × 50 mm 316 spring-gate carabiner for the derig, marked with its load rating ([one seller lists 100 kg](https://www.galaxus.nl/en/s3/product/kleinsorge-snap-hook-din-5299-form-c-length-50-mm-wire-thickness-5-mm-load-capacity-100-kg-galvanise-22183777) for a galvanised one; it carries about half the load on the strop); M2 screws, one of them nylon with a head of 4 mm or less for the hole beside the radio antenna.

**Power switch:** a KCD11 mini rocker, 2 pin, 10 × 15 mm face (Cal, 2026-12-24). The hole is 9.2 × 14.0 mm in a wall thinned to 1.4 mm. [Hanxia's drawing](../../hardware/Scotch/reference/KCD11-2P_Hanxia_rocker_switch_drawing.pdf) asks for 9 × 14 mm in a panel 0.6 to 1.5 mm thick, but sellers differ, so **measure a real switch before printing**. To change the hole, set `switch_wide` and `switch_long` in the 3D model's back shell. Buy one marked 3 A or more: Hanxia's is rated only 1 A at 250 V AC and no lower than 0 °C, and a stalled servo can briefly draw about 2 A from a cold, low battery.

## The cord

One length of 3 mm 12-strand Dyneema, about 266 mm between the end eyes. Cal asked for it to be as short as possible (2026-12-25), because cord sliding over the soft shackle at a release could wear it. It was about 464 mm. That cuts the slide from about 185 mm to about 86 mm, measured in the model.

**The buried tails are the limit.** Two tails of 126 mm (2 fids) need 252 mm, so don't make it any shorter. Samson's [Tuck Bury splice](https://www.samsonrope.com/docs/default-source/splice-instructions/12strand_c2_tuck_bury_eye_splice_hmpe_web.pdf?sfvrsn=c0f746b0_2) uses about that length, plus strand tucks. The tucks are fiddly and bulky in 3 mm cord, so the plan is a plain bury of the same length, locked and lock-stitched. **That is not a published Samson splice.** Their plain bury is 3.5 fids, or 221 mm, and two of those don't fit. Pull-test a sample before trusting it.

Make the eye for the pin 10 mm long inside, so that the carabiner's nose fits through. It is soft, so it still folds through the shackle. After the hand test releases, check the shackle for fuzz or glazing where the cord ran.

## What the firmware needs to do

The build is `receiver_servo_board` ([how it arms, fires and resets](../../README.md#custom-receiver-board-how-it-arms)). It has never run on a board. For this box:

- The servo arm is 5.5 mm and swings 150° from home. At the far end it is just past centre, which should keep the pin back with the power off.
- **Leave the arm at the far end until someone resets the box.** The strop can be slack for a moment, and a pin that springs back early could catch it.
- The magnet (4 × 2 mm) moves sideways with the pin. By calculation the sensor sees about 12 mT with the pin home and almost nothing with it out ([readings](../../hardware/ReceiverServo/README.md#pin-sensor)). Measure both on the first box.

## Checked, and not checked

- **Fit:** nothing overlaps in the model when held, halfway, released or pulled by hand. Clipped for the derig, the only overlap is the soft eye pressing 0.4 mm into the carabiner's wire.
- **Printed front at 1 kN for an hour:** 1.58 times what is needed, against a target of 1.5. **A poor print could break at 0.83 times that load, about 830 N**, so print it solid and load test every one.
- **Pin at 1 kN:** 2.99 times what is needed, against the same target.
- **Not checked:** the cover, knob, bar, cord and splices (including the shorter tails), wear on the shackle, the carabiner and noose, sudden loads, and whether the eye snags in a tight shackle. The shackle opening is drawn at about 15 × 20 mm, scaled from Cal's photos.

## Next

1. Do the [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX).
2. Repeat it with a real MG90S on a bench 5 V supply. Its stall current must stay under 0.8 A. Order the receiver boards only after that passes.
3. Load test to 1 kN and have a qualified person review it before any use over people.
