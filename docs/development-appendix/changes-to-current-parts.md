# Changes to the current parts

What was wrong in earlier versions of parts that are still in the current build, and what fixed it. The transmitter board has its own [change log](transmitter-board-log.md).

## Receiver board: from the solenoid version

The current [receiver board](../../hardware/ReceiverServo/README.md) started as a copy of the [solenoid board](solenoid-receiver-board.md). It was first drawn for the [three-ring release](three-ring-release.md) (Cal, 2026-12-23: "Redesign the board and box"). Later that day Cal chose a plain pin instead. The electronics, holes and plugs are the same for both; only the name printed on the board changed.

- **Gone:** the 20 V boost, the 1000 uF capacitor, the coil driver, the latch switch input and the 10 mm hole in the middle of the board.
- **New:** a 5 V servo supply that is off except during a release, a servo signal driver, and a magnetic sensor that sees whether the pin is home.
- **Cut away:** the board under and beside the ESP32's antenna.
- **Same:** the outer size, corner notches, screw holes, peg hole, USB-C, LEDs, battery and switch plugs, radio, ESP32, charger and 3.3 V supply.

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

## Receiver board v0.2

Cal asked for the findings in the [transmitter board review](../../hardware/reviews/transmitter-schematic-and-pcb-review-2026-12-22.pdf) to be fixed. These are the ones that also applied here, plus a fault found
while checking them. Nothing here has been measured.

| Finding | v0.1 | v0.2 |
|---|---|---|
| **The board would probably not start** (new) | R38 joined IO48 straight to the regulator's enable pin. Until the 3.3 V supply is up, the unpowered ESP32 clamps IO48 near 0 V, so the enable pin only reached about 0.6 V of the 1.1 V it needs | D5 (1N4148WS) in series. IO48 can lift the enable pin but never hold it down |
| **Battery cutoff drift** (7) | R24 1M, R23 510k: off at 2.96 V, on at 3.26 V. The enable pin's leakage (0.2 uA at most) could move that by 0.2 V | R24 200k, R23 100k, C25 1 uF, same as the transmitter: off at 3.01 V, on at 3.31 V, moved by 0.04 V at most. Uses about 14 uA while switched on |
| **Narrow power tracks** (8) | Battery, `V_SYS` and `VBUS` runs partly 0.4 to 0.6 mm | 0.8 mm, and wide copper from C4 and C5 right up to the 3.3 V regulator. Narrower only where the USB plug's pads limit it (0.55 mm), and where `VBUS` only feeds Q1's gate and the USB sensing |
| **ESP32 antenna** (10) | Board under and beside the antenna | Cut away from the top left corner notch to y 126.5, 5.9 mm deep, 1 mm inside corner. The arm left around the peg hole has no copper |

## Receiver board v0.2.1

The pin sensor moved 2 mm towards the magnet's home position (2026-12-24). By calculation, on v0.2 a pin about 6 mm out read the same as home, although its tip leaves the far cheek after 4.3 mm and is then held on one side only. The readings for both versions are in the [board's notes](../../hardware/ReceiverServo/README.md#pin-sensor).

## Receiver board v0.3

The [second review of the transmitter board](transmitter-board-log.md) (2026-12-25) found two faults that this board shared. Both are fixed here (2026-12-26), with the smaller changes that also apply. Everything is calculated, nothing is measured. The outline, holes, plugs and pin map have not changed.

| Finding | v0.2.1 | v0.3 |
|---|---|---|
| **The USB pull-up kept Q1 partly off on battery** | R8 10k let `VBUS` sit at about 2.3 V. On a 3.6 V cell a worst-case Q1 left 2.88 V, below the cutoff, while waiting. A stalled servo at 0 C collapsed the supply | R8 470R, `VBUS` about 0.6 V. The numbers are in the [board's notes](../../hardware/ReceiverServo/README.md#usb-pull-up-on-battery) |
| **The 3.3 V regulator's ground hung on one hole** | A 0.3 mm via drilled through U3's 0.25 mm wide ground pad, where solder can drain away | No hole in the pad. The top ground runs from C4 through the pad to C5, with two vias beside it |
| Power switch bounce | C25 1 uF | 4.7 uF, rides through about 70 ms. Switching on takes 0.4 to 1 s |
| Peak when USB is plugged in | C4 10 uF | 22 uF |
| USB sensing fed the ESP32 while it was off | R30 100k, R31 150k | 510k and 1M |
| USB surge part | no capacitor beside U5 | C32 100 nF |
| Other holes in solder pads | Q1, U4 | Moved out. Only the ESP32's ground pad has any left |

The servo's 5 V track and the regulator's enable track moved a little to make room. No part that was already on the board moved.

## Transmitter case

The SMA socket moved from the middle of the top face on 2026-12-23, because the cable's bulkhead ran into the light tunnel and screen frame.

The case doesn't need to be waterproof (Cal, 2026-12-23), so the inspection's gasket and screw-sealing findings are left out. The gasket, USB bung and O-ring have since been removed from the model, build steps and parts list.

The faults from the [inspection of 2026-12-22](https://claude.ai/artifact/AtMXJzpEaFMuySgj7KtAbw) are fixed in the model (2026-12-23), not yet printed:

| Fault | What changed |
|---|---|
| The screen frame's opening was 12.0 mm and the real ribbon is 12.5 mm wide | The opening is 14.5 mm, and the ribbon is modelled at its real width |
| The USB-C socket cleared the wall by only about 0.03 mm as the board went in | A 0.6 mm deep relief from the USB opening to the back rim |
| A FIRE button at the old 20 mm depth limit left no room for wires | The limit is 16 mm behind the panel, in the model and the parts list |
| The display pocket had 0.2 mm per side, the same as the panel's own tolerance | 0.35 mm per side |
