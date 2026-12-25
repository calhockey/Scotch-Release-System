# Receiver board

KiCad 10 project for the receiver, which lets go by [pulling out a pin](../../mechanical/pull-pin/README.md) with a small servo (MG90S size).

**Status: designed and checked in KiCad, not ordered, never built. Its firmware build is `receiver_servo_board`, which has never run on a board.** Don't flash the `receiver_board` build: that is for an
[earlier board](../../docs/development-appendix/solenoid-receiver-board.md). Builds from before 2026-12-24 would report "armed" here and never release. Newer ones stop when they find the wrong board.

**Board v0.3 (2026-12-26).** Don't build or order from older files. By calculation v0.1 would not have switched on, v0.2 could read a pin that is 6 mm out as [home](#pin-sensor),
and v0.2.1 could switch itself off on a part-used battery, even during a release. [What changed](../../docs/development-appendix/changes-to-current-parts.md#receiver-board-v03).

![top](docs/layout/receiver-servo-top-3d.png)
![bottom](docs/layout/receiver-servo-bottom-3d.png)

## Pins only this board uses

The other pins are the same as the transmitter's, see the [main README](../../README.md#custom-board-pin-map).

| ESP32 pin | Signal |
|---|---|
| IO2 | `USB_DET`: high when USB is plugged in |
| IO4 | `SRV_ARM`: start the 5 V boost |
| IO5 | `PIN_ADC`: pin sensor |
| IO6 | `SRV_PWM`: servo pulses |
| IO15 | spare (J4) |
| IO16 | `SRV_ADC`: boost voltage x 0.4 |
| IO17 | `SRV_FIRE`: servo power. Its 10k pull-down R37 also tells firmware which board this is |
| IO18 | `SRV_FLT`: low when the servo switch is limiting. Needs the ESP32's own pull-up |
| IO37 | spare (J4 pin 7) |
| IO47 | `HALL_PWR`: powers the pin sensor while it is read |
| IO48 | `PWR_HOLD`: keeps the 3.3 V supply on during a release |

## Plug J3 (JST PH, 3 pins)

| Pin | Net | MG90S wire |
|---|---|---|
| 1 | 5 V | red |
| 2 | GND | brown |
| 3 | signal | orange |

The servo's own plug is too tall for the box and has another pin order, so solder its lead to a JST-PH lead. No two neighbouring pins
can move the servo if they short.

## Servo supply

```
V_SYS -> U6 TPS61023 boost, 5.06 V -> U7 TPS2553 switch, 0.86 A limit -> J3 pin 1
SRV_ARM (IO4) --^            SRV_FIRE (IO17) --^        SRV_PWM (IO6) -> U8 5 V buffer -> J3 pin 3
```

**The servo can't move at power-up, reset or a brownout.** Three things must all be right at once: the boost on, the switch on, and
valid pulses. Each has a pull-down, so all three are off while the ESP32 starts.

| Part | Value | Why |
|---|---|---|
| U6 TPS61023DRLR | R19 750k, R20 100k | 0.595 V x (1 + 750/100) = 5.06 V. It disconnects the output when off ([datasheet](../Scotch/reference/TPS61023_TI_boost_datasheet.pdf), features) |
| L2 | FNR4030S1R0MT, 1 uH | TI's value. Saturates at 5.3 A or more ([datasheet](../Scotch/reference/FNR-S_Changjiang_inductor_series_datasheet.pdf), p9), well above the 2 A a stalled servo draws from a low, cold cell |
| C15, C16 / C18, C22, C19 | 22 uF each | Boost input / output, C19 beside U7 |
| U7 TPS2553DBVR | R35 30k | Limits the servo to 0.80 to 0.94 A ([datasheet](../Scotch/reference/TPS2553_TI_current-limit_switch_datasheet.pdf), eq 2). An MG90S was [measured](https://protosupplies.com/product/servo-motor-micro-mg90s/) at 0.7 A stalled and 0.12 to 0.25 A moving |
| U8 SN74AHCT1G125 | R33 470R, R34 10k | Lifts the 3.3 V pulses to 5 V. It runs from the servo's own supply, so an unpowered servo gets no signal either |
| R21, R22, C20 | 150k, 100k, 10 nF | `SRV_ADC` reads 2.02 V when the boost is right |
| R38, D5 | 100k and a 1N4148WS to `PWR_EN` | See the next section |

**On a nearly flat battery** (calculated, with an assumed 0.37 ohm for cell, plugs and tracks at 25 C and 0.6 ohm at 0 C):

| Cell | Servo stalled (0.7 A), 25 C | Servo stalled (0.7 A), 0 C | Servo moving (0.25 A), 0 C |
|---|---|---|---|
| 3.85 V | 3.39 V | 3.01 V | 3.58 V |
| 3.6 V | 3.10 V | 2.65 V | 3.31 V |
| 3.3 V | 2.73 V | about 2.1 V at best, may collapse | 2.97 V |

The numbers are `V_SYS`, the voltage left for the whole board. The 3.3 V supply runs down to 1.3 V, but the battery cutoff trips at 3.01 V, so a stalled servo could switch the receiver off in the
middle of a release. `PWR_HOLD` stops that: firmware drives it high just before a release and turns it back into an input afterwards.
With it high, the regulator's enable pin stays at 1.5 V or more even with `V_SYS` at 2.10 V, and it only lets go below 1.03 V.
The current limit is there for the same reason: at 1.16 A the supply would collapse at 0 C even on a nearly full cell.

## Pin sensor

U9 is a DRV5055A1 magnetic sensor at latch (7.5, 12.2), on the battery side. A 4 x 2 mm N52 magnet moves sideways with the pin, about 7.5 mm
in front of it. The readings below are calculated for that magnet, not measured, and each 0.5 mm of gap changes them by 15 to 20%.

| Pin pulled out by | 0 mm (home) | 2 mm | 4 mm | 6 mm | 8 mm | 10.3 mm (out) |
|---|---|---|---|---|---|---|
| `PIN_ADC` away from 1.65 V | 0.73 V | 0.73 V | 0.51 V | 0.26 V | 0.10 V | 0.02 V |
| v0.2, for comparison | 0.51 V | 0.73 V | 0.73 V | 0.51 V | 0.26 V | 0.09 V |

**v0.2.1 moved the sensor 2 mm towards the magnet's home position.** On v0.2 the magnet passed right over the sensor, so a pin 6 mm out read the same as home, although
its tip leaves the far cheek after 4.3 mm. Now the reading only falls after the first 2 mm. With the firmware's bands, "home" ends at about 3.4 mm and "out" starts at about
9 mm. If the magnet or sensor sits 0.5 mm off, "home" still ends by 4.2 mm.

The sensor reads up to 22 mT at 3.3 V and the magnet gives about 12 mT, so there is some room for a stronger one. It shows how far the pin has moved, not just open or closed, so firmware can
warn about a pin that is only partly home. A missing magnet or a broken sensor reads "not home". Magnets vary, so store each unit's own home and out readings.

## What the firmware has to do

The build is `receiver_servo_board`: [how it works and how to set up a box](../../README.md#custom-receiver-board-how-it-arms). It compiles and its unit tests pass, but it has never run on a board. The rules it follows:

1. **Check the board:** IO17 reads low against the ESP32's pull-up here, and high on the solenoid board.
2. **ARM:** refuse if the pin isn't home, the cell is under 3.6 V or `SRV_ADC` doesn't read a boost of 4.7 to 5.4 V. The boost is only on for about 10 ms, so the radio stays quiet while it listens.
3. **FIRE:** `PWR_HOLD` high and boost on, pulses at the "release" angle (150 degrees from home) 5 ms later, then `SRV_FIRE` high at 15 ms. After 0.8 s
   everything goes off in the reverse order, and 50 ms later it checks that the pin has stayed out. **The arm is left there.** The strop can be slack for a moment, and
   a pin that springs back could catch it.
4. **Pin not out:** try again the same way, three times in all, then report a failed release. It doesn't go back to "home" between tries. `SRV_FLT` low is noted on the console, but the pin decides.
5. **RESET:** drive the arm "home" for 0.8 s, only when a person asks for it and is holding the pin out with the knob. Never by itself at
   power-up: if the board restarted in the middle of a release, that would let the pin spring back. Ask by [plugging in a USB cable twice within 5 s](../../README.md#custom-receiver-board-how-it-arms) (Cal, 2026-12-24).
6. Never enable the ESP32's pull-ups on IO4, IO6 or IO17, except for the short board check on IO17.

After a release the servo has no power. The arm stops just past centre, which should hold the pin out on its own (not tested). While the arm is there the pin
can't read "home", so a box that hasn't been reset can't be armed. The exception is a box whose release failed: it can be armed again to have another go.

**What this board can't tell:**

- **Whether the box fell.** It only knows that the pin came out. `FIRED` means "pin out", so the transmitter says `ALL FIRED`, not "released", and someone still has to look at the line.
- **Whether a derig carabiner is still on.** For the derig, a carabiner [clips the strop back to itself](../../mechanical/pull-pin/README.md#reattaching). That box can't release by
  radio or by the knob, but its pin can still be home, so it arms and reports `FIRED` as normal. Take every carabiner off before relying on a release.

At the release the box hangs upside down under the tight highline, with its antenna pointing down. The servo and the pin sensor work the same either way up.

## Battery cutoff

The 3.3 V supply switches off at 3.01 V and back on at 3.31 V (R24 200k, R23 100k, C25 4.7 uF, as on the transmitter). The divider uses about 14 uA while switched on.
C25 keeps the supply on through about 70 ms of a bouncing power switch, and makes switching on take 0.4 to 1 s.
The enable threshold is 1.07 to 1.13 V rising and 0.97 to 1.03 V falling ([TPS63802 datasheet](../Scotch/reference/TPS63802_TI_buck-boost_datasheet.pdf), section 8.5), so the cutoff
can sit anywhere from 2.92 to 3.10 V. D5 is needed because of R38: without it, the unpowered ESP32 would hold IO48 down and the board could not switch on.

## USB pull-up on battery

The ESP32's USB pull-up is on from every reset. On battery it feeds the `VBUS` net through the diodes inside U5, and `VBUS` drives the gate of Q1, the battery's switch.
R8 has to hold `VBUS` low enough for Q1 to turn fully on, so it is **470R**: `VBUS` sits at about 0.6 V. At the old 10k it sat at about 2.3 V. These are calculated, from the AO3401A's datasheet curves:

| `V_SYS` on a 3.6 V cell, worst-case Q1 | R8 10k (up to v0.2.1) | R8 470R (v0.3) |
|---|---|---|
| Waiting, 25 C | 2.88 V, below the 3.01 V cutoff | 3.53 V |
| Servo stalled, 25 C | 2.35 V | 3.12 V |
| Servo stalled, 0 C | collapses | 2.61 V |

With the servo stalled, a typical Q1 did no better at 10k. The firmware doesn't arm below 3.6 V. The 470R costs about 1.4 mA from the battery while the pull-up is on. The transmitter uses 680R. Here the last row would still collapse at 680R, because of the servo's current.

## Layout (v0.3, 2026-12-26)

69 x 38.5 mm, 1.6 mm, 4 layers (signal and ground, solid ground, 3.3 V plane, signal and ground; JLCPCB stackup JLC04161H-7628). KiCad 10.0.9: **0 errors, 0 unconnected, matches the
schematic**. Two warnings are left, both where the ESP32's printed outline crosses the board edge.

![copper](docs/layout/receiver-servo-copper-front-back.png)

Positions use x = 136 - x_latch and y = 124.5 - y_latch, in the box model's own coordinates.

- **Heights:** the mated plugs are the tallest parts, about 8 mm (usual figure, measure a real plug). L2 is 3.0 mm.
- **Boost (TPS61023 datasheet, Fig 10-1):** in the top right corner. Output capacitors right beside U6, switch copper about
  6 mm long, and ground vias round it. It only runs for moments, never while the radio is listening.
- **3.3 V supply:** the top ground runs unbroken from C4 through U3's ground pad to C5, with two vias beside the pad and none in it (TPS63802 datasheet Fig 12-1).
- **Servo and main power:** 0.8 to 1.0 mm tracks, over the solid ground layer all the way (Hayes Ch 13 p107).
- **Pin sensor:** C21 beside it. It is 4 mm from the radio module, so read it while the radio is not sending.
- 46 part references are hidden because there was no room for them; they are still on F.Fab.
- H1 and H2 are not in the schematic: leave "Delete footprints with no symbols" unticked in F8.

`ReceiverServo.kicad_pcb` is the source of truth.

**The cut-out at the ESP32's antenna:**

- The last 6 mm of the ESP32 module sits over air. Don't press on it.
- The hole at (103.5, 128.8) is now 2.3 mm from the cut edge. Use a nylon M2 screw with a head no wider than 4 mm, and no washer.
- One of the box's steel back screws runs a few millimetres from the antenna, which will still cost some Wi-Fi and Bluetooth range.
  The receiver uses neither today: its radio link is the E22.

## Ordering from JLCPCB

**Don't order until the release and the servo have been tested**, see below. The files are ready. JLCPCB fits every part, on
the Standard service. Standard only takes boards of 70 x 70 mm and up, so two receivers are joined in a 75 x 97 mm [panel](panel/ReceiverServo-panel.kicad_pcb).

| Question on the order form | Answer |
|---|---|
| Gerber file | [`jlcpcb/gerbers.zip`](jlcpcb/gerbers.zip), 4 layers, 75 x 97 mm |
| Delivery format | Panel by Customer, 1 column x 2 rows |
| PCB quantity | 5 panels (the minimum), which is 10 bare boards |
| Board options | 1.6 mm, lead-free HASL, tented vias, regular 0.2 mm outline tolerance, no special stackup or impedance control |
| Order number | Specify position (it is printed over `JLCJLCJLCJLC` on the bottom rail) |
| Assembly | Standard, top side |
| Assembly quantity | It counts panels: 2 panels make 4 receivers, 5 make 10 |
| Edge rails, alignment marks and tooling holes | Added by customer |
| Confirm parts placement | Yes (US$0.45), JLCPCB then shows its placement for approval first |
| Parts list and placement | [`jlcpcb/bom.csv`](jlcpcb/bom.csv) and [`jlcpcb/cpl.csv`](jlcpcb/cpl.csv). Choose "Complete File", because they list both boards: `C1` on the first is `C1_2` on the second |

Parts and assembly come to about US$211 for four receivers or US$300 for ten (JLCPCB prices on 2026-12-26). That leaves out bare boards, shipping, GST and the servos.

All parts are in stock. Extended on purpose: U6, U7, U8, U9, L2 and the parts the transmitter also has as Extended. In JLCPCB's preview, check pin 1 on U1 to
U9, Q1, Q3 and the plugs, and the polarity of D1 to D5.

**Snapping the boards apart.** Bend each tab a little at a time with the parts facing you, holding the board right beside the tab, and file the stubs flush so
the board drops into the box. Do it before plugging anything in.

After changing the board, run `python3 hardware/tools/jlcpcb/order_files.py ReceiverServo` ([how](../tools/jlcpcb/README.md)).

## Before ordering

1. **Do the [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX)** of the release, at very light loads too.
2. **Repeat it with a real MG90S on a bench 5 V supply:** its stall current must stay under 0.8 A, and it must pull the pin at the
   [loads the box can see](../../mechanical/pull-pin/README.md#loads).
3. **Time the 150 degree swing.** The firmware allows about 0.8 s. Some cheap servos also twitch when power arrives, so check that it goes straight to "release".

## At first power-up

1. Switch it on from a battery with no USB plugged in. The 3.3 V supply (TP7) must come up within about a second: that checks D5.
   Then measure TP4 (`VBUS`), which should be about 1 V or less, and TP5, which should be within 0.1 V of TP6. That checks R8.
2. With nothing in J3, start the boost and measure TP12: about 5.06 V. TP13 should stay at 0 V until `SRV_FIRE` goes high.
3. Release on a cell near 3.5 V and check that the board doesn't reset.
4. Note `PIN_ADC` with the pin home, partly out and fully out.
5. Unplug USB with a cell near 3.5 V and check that the board doesn't reset.
6. Measure the voltage where the board cuts off and comes back: 3.01 V and 3.31 V planned.
7. Compare signal strength and lost packets with the 5 V boost on and off, at the same distance, in the closed box.
