# Three-ring release for the receiver

> **In progress (2026-12-23).** The receiver's box and board are being redesigned around this release (Cal, 2026-12-23). Nothing here has been built or tested, and every number is an estimate. **Don't hang anything over people on it.**

A three-ring release holds a big load with a small pin, the way a parachute's cutaway system does. Each stage of the chain cuts the force passed to the next one, so a small servo only has to pull a lightly loaded pin. The line load goes through cord and rings instead of the box.

The [3D model](https://claude.ai/artifact/2fsEauhPJELpz3JSfRNfxh) shows the concept, a drawn release and the reset steps. It shows how the parts move, and doesn't test for snags. It was drawn with the strop passing **under** the shackles; Cal has since chosen **through** them, and the box design follows that.

The solenoid latch in [`../latch`](../latch/README.md) stays as the fallback until this release has passed its tests.

## How it works

1. **Hanging.** A Dyneema harness splits into two legs at the eye on top of the box. One leg is the **strop**: it goes through the soft shackles that join two highline sections, and ends in a spliced loop. The other leg holds the **middle ring**. Each leg carries about half the line load (0.6 is used in the estimates, to allow for friction).
2. **Holding.** The middle ring passes through the strop's loop and folds back. The small ring passes through the middle ring in the same way, and a pin holds the last stage shut. It holds with no power.
3. **Release.** The servo lifts the pin 10 mm. The rings flip through one after another, the loop comes free, and the strop pulls back out through the shackles. The highline falls clear with only its own shackles on it. The strop stays with the box.
4. **By hand.** A red knob on top of the box pulls the same pin, for a flat battery or a failed board.
5. **Derig.** The loop goes back through the shackles, and one 5 × 50 mm spring-gate carabiner clips it straight to the middle ring. This skips the small ring, the pin and the servo, so the rings don't need a full reset on the line (Cal: "good enough for derig"). The rigger carries the clips.

> **A receiver clipped for derig cannot release, by radio or by the knob.** Take the carabiner off before relying on the release again.

## What is decided

| Decision | Detail |
|---|---|
| Strop route | Through the soft shackles, not under them (Cal, 2026-12-23) |
| Last ring | A spliced loop in 4 mm Dyneema, 50 mm long inside, instead of a large steel ring (Cal) |
| Splice | Buried tail to Samson's published instructions (Cal) |
| Derig clip | One carabiner from the loop to the middle ring (Cal) |
| Rings | Bought, welded 304 stainless. Middle: 4 mm wire, 20 mm inside. Small: 3 mm wire, 12 mm inside |
| Servo | MG90S size, 8 mm arm |
| Load targets | Unchanged: release cleanly at 400 N and hold 1000 N. The loads per receiver are in the [latch notes](../latch/README.md#1-loads-on-one-receiver) |

**The highline it has to fit:** Path webbing by Cong Gear, 20 mm wide. From Cal's photo of a tensioned line, the opening through the shackles is roughly 15 mm wide and 20 mm long. That is scaled by eye from the webbing, so measure it on the real rig. The loop has to pull back out through that opening.

## Being designed now

The box and board are being drawn together. Agreed so far, and still likely to change:

- **Board:** same 69 × 38.5 mm outline and mounting holes as the [solenoid board](../../hardware/Receiver/README.md). The 20 V solenoid supply, its capacitor and the coil driver go. It will be its own KiCad project, `hardware/ReceiverServo/`, beside the solenoid version.
- **Servo supply:** 5 V, limited to about 1 A. The servo gets power only for about 0.8 s during a release, so it can't twitch at power-up, on a reset or while arming. Three separate signals must all be right before it can move.
- **Pin sensor:** a magnet on the pin and a Hall sensor on the board, to show whether the pin is home. It replaces the latch switch.
- **After a release** the servo's power is cut with the pin up. It is reset by pushing the knob down by hand, which should turn the unpowered servo back.
- **Box:** a knob big enough for gloves, a window to see the pin, a way to lock the pin by hand, and room for the splice's tail.

The firmware on `main` still drives the solenoid. It needs changing for the servo and pin sensor once the board is settled.

## Not proven yet

| Question | Why it matters |
|---|---|
| **Does the soft loop let go cleanly?** | A steel ring stays round, but a loaded loop pulls tight and could pinch or drag on the middle ring. No example of a soft loop used as the last ring was found |
| **Does it release at light load?** | The line load is what flips the rings. In still air with 50 m gaps, each leg carries only about 17 N |
| **Does the strop come back out through the shackles** without snagging? | It has to leave through the small opening above |
| **Is the middle ring strong enough?** | About 1.29× at 1 kN on the line, by calculation, and only with the cord spread 8 mm wide on it. The target is 1.25× |
| **Everything else in the load path** | The small ring, cord, splice, carabiner, printed parts, ring welds and sudden loads haven't been checked |
| **Where does the splice's tail go?** | A common rule is 72 times the cord's thickness, about 290 mm in 4 mm cord, and the strop is only about 170 mm long. The tail would have to run up inside the box |

## First tests

1. Splice one loop, thread it with the two rings, hang about 40 kg on it and pull the pin by hand. Keep your feet clear of the weight.
2. Repeat at light load, down to about 2 kg, and with the strop through a real pair of soft shackles.
3. Pull it up to the 400 N release target and release it, measured on the LineScale 3 load cell.
4. Have a qualified person review it and test it to its full holding load before any use over people.
