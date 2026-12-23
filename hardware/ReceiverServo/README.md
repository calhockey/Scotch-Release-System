# Scotch receiver board, three-ring version

KiCad 10 project for the receiver that lets go with a [three-ring release](../../mechanical/three-ring) (Cal, 2026-12-23:
"Redesign the board and box"). A small servo (MG90S size) pulls a pin, instead of a solenoid tripping a latch.

It is a separate board. The solenoid board in [`../Receiver`](../Receiver/README.md) is unchanged and stays the fallback, because the
three-ring release has not been tested yet. **Status: designed and checked in KiCad, not ordered, never built. It has no firmware yet.**
Don't flash the `receiver_board` build: that is for the solenoid board. It would report "armed" and then not release, because it never
switches the servo's power on.

![top](docs/layout/receiver-servo-top-3d.png)
![bottom](docs/layout/receiver-servo-bottom-3d.png)

## What changed from the solenoid board

- **Gone:** the 20 V boost, the 1000 uF capacitor, the coil driver, the latch switch input and the 10 mm hole in the middle of the board.
- **New:** a 5 V servo supply that is off except during a release, a servo signal driver, and a magnetic sensor that sees whether the pin is home.
- **Same:** the outline, corner notches, screw holes, peg hole, USB-C, LEDs, battery and switch plugs, radio, ESP32, charger and 3.3 V supply.

| ESP32 pin | Solenoid board | This board |
|---|---|---|
| IO4 | `SOL_ARM` | `SRV_ARM`: start the 5 V boost |
| IO5 | `LATCH_SW` | `PIN_ADC`: pin sensor |
| IO6 | `SOL_FIRE` | `SRV_PWM`: servo pulses |
| IO16 | `CAP_ADC` | `SRV_ADC`: boost voltage x 0.4 |
| IO17 | not connected | `SRV_FIRE`: servo power. Its 10k pull-down R37 also tells firmware which board this is |
| IO18 | not connected | `SRV_FLT`: low when the servo switch is limiting. Needs the ESP32's own pull-up |
| IO47 | spare (J4) | `HALL_PWR`: powers the pin sensor while it is read |
| IO48 | not connected | `PWR_HOLD`: keeps the 3.3 V supply on during a release |
| IO37 | not connected | spare (J4 pin 7) |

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
| R38 | 100k to `PWR_EN` | See the next section |

**On a nearly flat battery** (calculated, with an assumed 0.37 ohm for cell, plugs and tracks at 25 C and 0.6 ohm at 0 C):

| Cell | Servo stalled (0.7 A), 25 C | Servo stalled (0.7 A), 0 C | Servo moving (0.25 A), 0 C |
|---|---|---|---|
| 3.85 V | 3.39 V | 3.01 V | 3.58 V |
| 3.6 V | 3.10 V | 2.65 V | 3.31 V |
| 3.3 V | 2.73 V | 2.10 V | 2.97 V |

The numbers are `V_SYS`, the voltage left for the whole board. The 3.3 V supply runs down to 1.3 V, but the battery cutoff trips at 2.96 V, so a stalled servo could switch the receiver off in the
middle of a release. `PWR_HOLD` stops that: firmware drives it high just before a release and turns it back into an input afterwards.
The current limit is there for the same reason: at 1.16 A the supply would collapse at 0 C even on a nearly full cell.

## Pin sensor

U9 is a DRV5055A1 magnetic sensor at latch (7.5, 14.2), on the battery side. A 5 x 2 mm N52 magnet moves with the pin. The box model
calculates 8.3 mT with the pin home, 5.9 mT at 1 mm raised, 3.9 mT at 2 mm and -0.3 mT fully raised. At 60 mV/mT that is about 0.5 V
from the 1.65 V middle with the pin home, and nothing when raised. The pin leaves the cord loop at about 5 mm.

It reports how far the pin has moved, not just open or closed, so firmware can warn about a pin that is only partly home. A missing
magnet or a broken sensor reads "not home". Magnets vary, so store each unit's own home reading.

## What the firmware has to do

1. **Check the board:** IO17 reads low against the ESP32's pull-up here, and high on the solenoid board.
2. **ARM:** refuse if the pin isn't home or the cell is under about 3.6 V. Start the boost, check `SRV_ADC` is about 2.0 V, then turn it
   off again so the radio stays quiet while it listens.
3. **FIRE:** `PWR_HOLD` high, boost on (starts in about 0.7 ms), pulses at the "home" angle, `SRV_FIRE` high, then the "release" angle. After
   about 0.8 s check the pin is up, and turn everything off in the reverse order.
4. **Pin still home, or `SRV_FLT` low:** try again, and report a failed release.
5. Never enable the ESP32's pull-ups on IO4, IO6 or IO17, except for the short board check on IO17.

After a release the servo has no power and the pin stays up. Pushing the knob down by hand turns the servo back.

## Layout, v0.1 (2026-12-23)

69 x 38.5 mm, 1.6 mm, 4 layers, the same stackup as the solenoid board. KiCad 10.0.9: **0 errors, 0 unconnected, matches the
schematic**. Three warnings are left: two where the ESP32's outline crosses the board edge, and one 0.3 mm track stub kept from the solenoid board.

![copper](docs/layout/receiver-servo-copper-front-back.png)

Positions use x = 136 - x_latch and y = 124.5 - y_latch, as before.

- **Heights:** the mated plugs are the tallest parts, about 8 mm (usual figure, measure a real plug). L2 is 3.0 mm.
- **Boost (TPS61023 datasheet, Fig 10-1):** in the top right corner, where the capacitor was. Output capacitors right beside U6, switch copper about
  6 mm long, and ground vias round it. It only runs for moments, never while the radio is listening.
- **Servo power:** 0.8 to 1.0 mm tracks, over the solid ground layer all the way (Hayes Ch 13 p107).
- **Pin sensor:** C21 beside it. It is 4 mm from the radio module, so read it while the radio is not sending.
- **R15** moved next to D4, to make room for the pin sensor.
- 46 part references are hidden because there was no room for them; they are still on F.Fab.
- H1 and H2 are not in the schematic: leave "Delete footprints with no symbols" unticked in F8.

`ReceiverServo.kicad_pcb` is the source of truth. It started as a copy of `Receiver.kicad_pcb`.

## Ordering from JLCPCB

**Don't order until the release and the servo have been tested**, see below. The files are ready:
[`jlcpcb/gerbers.zip`](jlcpcb/gerbers.zip), [`bom.csv`](jlcpcb/bom.csv) and [`cpl.csv`](jlcpcb/cpl.csv). The order form answers are the
[same as the solenoid board's](../Receiver/README.md#ordering-from-jlcpcb-parts-reviewed-2026-12-22): Standard assembly, top side, panels of two, 75 x 97 mm.

Parts and assembly come to about US$211 for four receivers or US$300 for ten (JLCPCB prices on 2026-12-23), about US$12 less than the solenoid board on
the same day. That leaves out bare boards, shipping, GST and the servos.

All parts are in stock. Extended on purpose: U6, U7, U8, U9 and L2, beside the ones the solenoid board already had. In JLCPCB's preview, check pin 1 on U1 to
U9, Q1, Q3 and the plugs, and the polarity of D1 to D4.

After changing the board, run `python3 hardware/tools/jlcpcb/order_files.py ReceiverServo` ([how](../tools/jlcpcb/README.md)).

## Before ordering

1. **Test the release** under load, including light loads.
2. **Test the servo on a bench 5 V supply:** its stall current must stay under 0.8 A, and it must pull the loaded pin.
3. **Test the servo signal:** some cheap servos twitch when power arrives. This one is only powered during a release, but check that it
   starts from "home" and doesn't stall against the guard.

## At first power-up

1. With nothing in J3, start the boost and measure TP12: about 5.06 V. TP13 should stay at 0 V until `SRV_FIRE` goes high.
2. Release on a cell near 3.5 V and check that the board doesn't reset.
3. Note `PIN_ADC` with the pin home, partly up and fully up.
4. The [solenoid board's checks](../Receiver/README.md#before-ordering-and-at-bring-up) for the battery cutoff, USB unplugging and the radio apply here too.
