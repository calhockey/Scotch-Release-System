# Pull-pin release for the receiver

> **In progress (2026-12-23).** Cal chose this plain pin in place of the [three rings](../three-ring/README.md). Nothing here has been built or tested, and every number is an estimate. **Don't hang anything over people on it.**

**Why it changed:** the release happens after the highline is tensioned. The highline holds itself up, and what drops is the curtain line, with little tension left in it. The rings were there to let a small servo release a heavy load, which is no longer the job. A plain pin has fewer parts, and only a slim cord eye has to come out through the soft shackle, not a 37 mm steel ring.

[![The released eye coming out through the soft shackle](slow-motion/pull-pin-release-still.jpg)](slow-motion/pull-pin-release-slow-motion.mp4)

- **[Slow-motion video](slow-motion/pull-pin-release-slow-motion.mp4)** (22 seconds, works on a phone). Drawn motion, not a simulation or a test.
- **[3D model](https://claude.ai/artifact/2fsEauhPJELpz3JSfRNfxh)**, with a drawn release and the reset steps.
- **[Hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX)**, with a shopping list. Do this first.

## How it works

1. **Held.** One 3 mm Dyneema cord hangs the box from the curtain line. One end is fixed to a steel bar in the box. The other end is the strop: it goes down, through the soft shackle and back up to the box, where its spliced eye sits on a 5 mm steel pin. A spring keeps the pin in, so it holds with no power.
2. **Release.** The servo pulls the pin 10 mm sideways and the eye drops off.
3. **The curtain line falls**, taking the box with it. The strop pulls out through the shackle and stays with the box. The highline stays up, with nothing left on it.
4. **By hand.** Pull the red knob on the side of the box. It moves the same pin.
5. **Reset or derig.** Pull the knob and turn it so that it rests on its post. Pass the eye through the shackle and up into the slot, then turn the knob back. Look in the window to see that the pin goes right through the eye, then tug the strop. This needs no battery and no extra clip. After a radio release, the servo has to go back to its home position first.

## Loads

| Case | Load on one box |
|---|---|
| Normal release, by estimate | 9 to 14 N |
| Last box still on when all the others have let go | about 42 N on a 500 m line, 85 N on 1 km, 170 N on 2 km |
| Most the servo should release | about 165 N, or 75 N with a weak servo and a sticky pin |
| Holding target | 1,000 N |

The first two rows assume a 10 g/m curtain line and 0.4 kg for each box and biner. **It will not release at 400 N**, which was the old target; Cal gave that up with this choice. On long lines the last box could hold more than a weak servo can release, so test the servo before relying on it there.

## The box

65 × 74 × 54 mm, for the [same board](../../hardware/ReceiverServo/README.md) as the three-ring box. The lower front is stepped back so that the strop hangs clear, and the tongue is gone.

| File | Print | Lay it on | Supports |
|---|---|---|---|
| `front.stl` | PETG, 5 walls, **solid** | as in the 3MF | yes |
| `shell.stl` | PETG, 4 walls, 25 % | as in the 3MF | yes |
| `cover.stl` | PETG, 4 walls, 30 % | as in the 3MF | none |
| `carrier.stl` | PETG, 5 walls, solid | as in the 3MF | yes |
| `knob.stl` | PETG, 5 walls, 40 % | as in the 3MF | none |
| `cap.stl` | PETG | as in the 3MF | none |

`pull-pin-receiver-box.3mf` has them all laid out (about 117 g of PETG plus supports). `pull-pin-receiver.step` is the whole assembly. The model's source is in `3d-builds-source/`.

**To buy:** MG90S servo; 5 mm stainless rod, cut to 73 mm, inner end rounded and polished, with a flat for the grub screw; 5 × 24 mm stainless dowel pin; two shaft collars, 5 mm bore, 10 mm outside, 6 mm wide; spring, 0.5 mm wire, 7 mm outside, 25 mm free; 4 × 2 mm N52 magnet; M3 × 28 (4) and M3 × 10 (4) screws; M3 grub screw; M3 and M2 brass inserts; three 2.5 mm nylon spacers; M2 screws, one of them nylon with a head of 4 mm or less for the hole beside the radio antenna.

**Power switch:** the hole fits a 10 × 15 mm snap-in rocker (KCD11 size). Cal hasn't confirmed this choice.

## The cord

One length of 3 mm 12-strand Dyneema. Each end eye has a buried tail to Samson's instructions (Cal): 3.5 fids, which is 221 mm in 3 mm cord. Both tails need 442 mm and there is about 464 mm between the eyes, so don't shorten the strop.

## What the firmware needs to do

There is no firmware for the servo board yet. For this box:

- The servo arm is 5.5 mm and swings 150° from home. At the far end it is just past centre, which should keep the pin back with the power off.
- **Leave the arm at the far end until someone resets the box.** The strop can be slack for a moment, and a pin that springs back early could catch it.
- The magnet now moves sideways and is smaller (4 × 2 mm). By rough scaling the sensor sees about 10 mT with the pin home and about 0 with it out. Measure both on the first box.

## Checked, and not checked

- **Fit:** nothing overlaps in the model when held, halfway, released or pulled by hand.
- **Printed front at 1 kN for an hour:** 1.58 times what is needed, against a target of 1.5. **A poor print could break at 0.83 times that load, about 830 N**, so print it solid and load test every one.
- **Pin at 1 kN:** 2.99 times what is needed, against the same target.
- **Not checked:** the cover, knob, bar, cord and splices, sudden loads, and whether the eye snags in a tight shackle. The shackle opening is drawn at about 15 × 20 mm, scaled from Cal's photos.

## Next

1. Do the [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX).
2. Repeat it with a real MG90S on a bench 5 V supply. Its stall current must stay under 0.8 A. Order the receiver boards only after that passes.
3. Load test to 1 kN and have a qualified person review it before any use over people.
