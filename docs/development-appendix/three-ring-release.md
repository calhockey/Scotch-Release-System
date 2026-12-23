# Three-ring release for the receiver

> **Superseded (2026-12-23): don't make these parts.** Cal chose a [plain pull-out pin](../../mechanical/pull-pin/README.md) instead. The highline holds itself up at the release and the curtain line drops with little tension, so the rings aren't needed. The rings were there to let a small servo release a heavy load, and their 37 mm steel ring had to come out through the shackle; the pin only needs a slim cord eye. The text below is the old design as it stood, including its picture of the highline falling. Nothing here was built or tested, and links to the 3D model and hand test now open the pin version.

A three-ring release holds a big load with a small pin, the way a parachute's cutaway system does. Each stage of the chain cuts the force passed to the next one, so a small servo only has to pull a lightly loaded pin. The line load goes through cord and rings instead of the box.

The [3D model](https://claude.ai/artifact/2fsEauhPJELpz3JSfRNfxh) shows the concept, a drawn release and the reset steps. It shows how the parts move, and doesn't test for snags. It has the printable box, the real board outline and the strop going **through** the soft shackle.

[![The large ring turning edge-on in the soft shackle, from the slow-motion video](../../mechanical/three-ring/slow-motion/three-ring-release-still.jpg)](../../mechanical/three-ring/slow-motion/three-ring-release-slow-motion.mp4)

**[Slow-motion video of the release](../../mechanical/three-ring/slow-motion/three-ring-release-slow-motion.mp4)** (21 seconds, works on a phone). The motion is drawn, not simulated or tested. The soft shackle gap is drawn at 43 mm so that the ring fits through; it scales to about 20 mm in the photos, so the video doesn't show that the ring gets through the real one. The same steps are in the 3D model: Try it, then "Slow motion".

The solenoid latch in [`../latch`](solenoid-latch.md) stays as the fallback until this release has passed its tests.

## How it works

1. **Hanging.** A Dyneema harness splits into two legs at the eye on top of the box. One leg is the **strop**: it goes through the soft shackles that join two highline sections, and ends in a welded **large ring**, spliced on. The other leg holds the **middle ring**. Each leg carries about half the line load (0.6 is used in the estimates, to allow for friction).
2. **Holding.** The middle ring passes through the large ring and folds back. The small ring passes through the middle ring in the same way, and a pin holds the last stage shut. It holds with no power.
3. **Release.** The servo lifts the pin 10 mm. The rings flip through one after another, the large ring comes free, and the strop pulls it back out through the shackle edge-on. The highline falls clear with only its own shackles on it. The strop stays with the box.
4. **By hand.** A red knob on top of the box pulls the same pin, for a flat battery or a failed board.
5. **Derig.** The large ring goes back through the shackle, and one 5 × 50 mm spring-gate carabiner clips it straight to the middle ring. This skips the small ring, the pin and the servo, so the rings don't need a full reset on the line (Cal: "good enough for derig"). The rigger carries the clips.

> **A receiver clipped for derig cannot release, by radio or by the knob.** Take the carabiner off before relying on the release again.

## What is decided

| Decision | Detail |
|---|---|
| Strop route | Through the soft shackles, not under them (Cal, 2026-12-23) |
| Large ring | Welded 316 stainless, 6 mm wire, 25 mm inside, 37 mm across, spliced onto the strop (Cal, 2026-12-23: a soft loop might not hold its shape; use 316; make it smaller). It replaces the soft loop, which is in the git history. **Open:** it may snag in the soft shackles (Cal), so a [sleeved loop](#two-ends-to-try) is drawn as the other option. The hand test picks one |
| Splice | Buried tail to Samson's published instructions (Cal): 3.5 fids, which is 221 mm in 3 mm cord. See [the cord](#the-cord) |
| Derig clip | One carabiner from the large ring to the middle ring (Cal) |
| Rings | Bought, welded 316 stainless (Cal). Middle: 4 mm wire, 15 mm inside. Small: 2 mm wire, 10 mm inside. Each has to fit through the next, which sets how small the large ring can be |
| Servo | MG90S size, 8 mm arm |
| Load targets | Unchanged: release cleanly at 400 N and hold 1000 N. The loads per receiver are in the [latch notes](solenoid-latch.md#1-loads-on-one-receiver) |

**The highline it has to fit:** Path webbing by Cong Gear, 20 mm wide. From Cal's photo of a tensioned line, the opening through the shackles is roughly 13 to 15 mm wide and 19 to 20 mm long. That is scaled by eye from the webbing, so measure it on the real rig. **The 37 mm ring has to come out through the shackle edge-on**, and needs about 40 mm between the webbing loops and 14 mm between the strands. The photo shows about half that length, so the model is drawn with a longer shackle, 43 mm. Check it on the real rig.

## Two ends to try

The strop can end in the welded ring or in a spliced Dyneema loop with two printed TPU sleeves. Each has one doubt, and the **[hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX)** (shopping list and steps) settles it. In the 3D model, set `strop_end` to 0 for the ring or 1 for the loop. The Try it and Full reset tabs only show the ring.

| End | Letting go of the other rings | Coming out through the shackle |
|---|---|---|
| Welded ring, 37 mm across | Should be easy, because the hole stays round | Doubtful: the gap scales to about 14 × 20 mm in Cal's photos |
| Sleeved loop | Doubtful: under load it pulls into a narrow V, and by a rough calculation it could catch on the middle ring | Should be easy: it folds to about 11 × 6 mm |

The Dyneema carries all the pull. The TPU only shapes the loop while the rings are threaded, and is too soft to hold it open under load. The top of the loop stays bare, so the sleeve isn't crushed against the ring. Print two of `stl/sleeve.stl` in TPU, solid, lying flat, and thread them on before closing the splice.

## The board and servo

The box and board were drawn together. Both are first versions, so expect changes:

- **Board:** same 69 × 38.5 mm outline and mounting holes as the [solenoid board](solenoid-receiver-board.md), except that the top left is cut away so the ESP32's antenna end hangs clear of the board. The 20 V solenoid supply, its capacitor and the coil driver go. It is its own KiCad project, [`hardware/ReceiverServo/`](../../hardware/ReceiverServo/README.md), laid out but not ordered.
- **Servo supply:** 5 V, limited to about 0.86 A. The servo gets power only for about 0.8 s during a release, so it can't twitch at power-up, on a reset or while arming. Three separate signals must all be right before it can move.
- **Is it strong enough?** On paper, yes. At 400 N on the line the pin should need about 7 to 10 N, counting friction and the spring. An MG90S gives about 22 N at 5 V on the 8 mm arm, and a weak copy perhaps 15 N. It would run out at about 700 N on the line in the worst case (weak copy, sticky pin), or 1,000 N and up with a good servo. The smaller rings put about 60 % more load on the pin than the 42 mm set did. The hand test measures the real pull.
- **Pin sensor:** a 5 × 2 mm magnet on the pin's carrier and a Hall sensor on the board at latch (7.5, 14.2), to show whether the pin is home. By calculation the sensor sees about 8 mT with the pin home and about -0.3 mT with it raised. It replaces the latch switch.
- **After a release** the servo's power is cut with the pin up. It is reset by pushing the knob down by hand, which should turn the unpowered servo back.
- **Box:** drawn and ready to test print, see [The box](#the-box).

**There is no firmware for this board yet.** Never flash the solenoid board's `receiver_board` build on it: it would report "armed" but never release. See [what the firmware has to do](../../hardware/ReceiverServo/README.md#what-the-firmware-has-to-do).

## The box

65 × 74 × 54 mm, plus an 11 mm tongue below, about the size of the solenoid box. It holds together with four M3 screws from the back and four in the servo cover. The rings are at the left of the front, and the strop comes down on the right.

- **Knob:** 21 mm across and 17 mm tall. Lift it and turn it 25° or more, and it rests on a post that holds the pin up. That leaves both hands free to thread the rings, with no battery.
- **Pin window:** the pin shows in a small window where the pink cord loops round it. Check there, then tug the cord.
- **Servo:** it only pushes the pin up from below, so the knob works whatever the servo is doing.
- **Power switch:** a hole for a 10 × 15 mm snap-in rocker (KCD11 size). This is new and not agreed with Cal.

| File | Print | Lay it on | Supports |
|---|---|---|---|
| `front.stl` | PETG, 5 walls, 40 % | its back | a little, under the knob's post |
| `shell.stl` | PETG, 4 walls, 25 % | its back | under the antenna chimney |
| `cover.stl` | PETG, 4 walls, 30 % | its front | none |
| `carrier.stl` | PETG, 5 walls, solid | see the STL | none |
| `knob.stl` | PETG, 5 walls, 40 % | its base | none |
| `clamp.stl`, `cap.stl` | PETG | see the STL | none |
| `sleeve.stl` (2, sleeved loop only) | TPU, solid | its side | none |

`three-ring-receiver-box.3mf` has all of them laid out with these settings. `receiver-three-ring.step` is the whole assembly. The source is the [3D model](https://claude.ai/artifact/2fsEauhPJELpz3JSfRNfxh), with a copy in `3d-builds-source/`.

**To buy:** MG90S servo; 3 mm stainless rod, 66 mm, with a 5 mm flat; two 3 mm shaft collars, 7 mm outside; spring 0.4 mm wire, 5 mm outside, 25 mm free; 5 × 2 mm N52 magnet; three rings; M3 × 28 (4), M3 × 10 (4) and M3 × 8 (2) screws; an M3 grub screw; M3 and M2 brass inserts; 2.5 mm nylon spacers (3); M2 screws, one of them nylon for the hole beside the radio antenna.

**Checked in the model:** nothing overlaps when held, halfway, released, pulled by hand or clipped for the derig. The strength of the printed parts has not been checked. They don't carry the line, but they do take the cords' side pull.

## The cord

One length of 3 mm 12-strand Dyneema runs from the middle ring, up through the box, round the top eye and down to the strop's large ring. Samson's AmSteel-Blue in 3 mm is listed at [1,000 kg minimum, spliced](https://www.samsonrope.com/amsteel--blue).

Samson's [Class II eye splice](https://www.manualsdir.com/manuals/627943/samson-12-strand-class-ii-eye-splice.html) buries the tail over 3.5 fid lengths, tapers it, then lock-stitches it. A fid is about 21 times the cord's thickness ([size table](https://osha.oregon.gov/edu/grants/wrd/Documents/osuforest/eyesplice12strand.pdf); it starts at 3/8 in, so 3 mm is scaled down from it). That makes 221 mm for each end. The strop was made 48 mm longer so that both tails fit end to end, about 440 mm in the roughly 460 mm between the eyes, which hangs the line 24 mm lower. Don't shorten the strop.

Samson's product page names a shorter splice, the Tuck Bury, for this rope. It could shorten the strop later.

## Not proven yet

| Question | Why it matters |
|---|---|
| **Do the rings stay round enough?** | In 316, the large ring calculates at 1.52× on where the steel first starts to bend, at 1 kN on the line. The middle ring calculates at 0.6× (target 1.25), all of it at the two small spots where the large ring presses on it; the rest of the ring is lightly stressed. Breaking is a different and much higher number: one seller lists [2,200 lb (9.8 kN) for a 4 × 20 mm welded ring and 5,900 lb (26 kN) for 6 × 30 mm](https://usstainless.com/hardware/rings-d-rings-and-triangles/stainless-steel-316-round-ring-welded-5-32-x-1-3-16-4mm-x-30mm-marine-grade/), against about 600 N on each. No rating was found for these exact sizes. Check for dents and ovalness after pulling to full load |
| **Does it release at light load?** | The line load is what flips the rings. In still air with 50 m gaps, each leg carries only about 17 N |
| **Does the sleeved loop let go of the middle ring** under load? | It pulls narrow and could catch as the middle ring comes out through it |
| **Does the strop come back out through the shackles** without snagging? | The 37 mm ring has to turn edge-on and leave through the shackle, so it needs the longer opening above. The model doesn't test this |
| **Everything else in the load path** | The small ring, cord, splice, carabiner, printed parts, ring welds and sudden loads haven't been checked |
| **Does the splice hold in cord this thin?** | The full tail fits, with only about 20 mm to spare. Pull-test a sample |
| **Can a hand push the pin back down?** | It has to turn the unpowered servo backwards. Try it with the real servo |

## First tests

1. Do the [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX) with both ends of the strop, at about 3, 20 and 41 kg (400 N), through a real soft shackle. Measure the line load and the pull on the knob. Keep the weight close to the ground and your feet clear.
2. Repeat the 400 N release with a real MG90S lifting the pin on a bench 5 V supply. Order the boards only after that passes.
3. Have a qualified person review it and test it to its full holding load before any use over people.
