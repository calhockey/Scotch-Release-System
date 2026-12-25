# Receiver board

**Status (2026-12-23): the fallback, don't order this version.** The board in [`hardware/Receiver`](../../hardware/Receiver) is v0.2, which fires a 12 V solenoid. It is laid out and reviewed,
with JLCPCB order files ready, but not ordered, built or measured. The receiver has moved to a [pull-out pin](../../mechanical/pull-pin/README.md) worked by a servo (Cal, 2026-12-23),
which has its own board in [`../ReceiverServo`](../../hardware/ReceiverServo/README.md). Everything below describes the solenoid version.

**Two known faults, not fixed here (2026-12-26):** R8 (10k) lets the USB pull-up keep Q1 partly off on battery, and U3's ground pad has a via drilled through it.
The servo board's [v0.3](changes-to-current-parts.md#receiver-board-v03) fixes both. Make the same changes here before ever ordering this version.

KiCad 10 project for the receiver (the unit on the curtain line that fires the latch solenoid).
It is a copy of the transmitter project in [`../Scotch`](../../hardware/Scotch/README.md) (Cal, 2026-12-21:
two separate projects), with these changes:

- **Removed:** the e-paper display (J1, its boost L2/Q2/D7-D9 and caps C15-C24, R20, R33 /
  `3V3_EPD`) and the FIRE input half (R18, D6, R19, C14). The transmitter's J3 ARM/FIRE connector is gone.
- **Latch input:** the old ARM input (R16, D5, R17, C13) now reads the latch switch. Net `LATCH_IN`
  at the connector, `LATCH_SW` at IO5. R16 is 3.3k, so 1 mA flows while latched: at 1M, damp leakage under
  about 330k read as "latched". It needs a gold-contact switch (Omron D2F-01L, see
  [parts list](solenoid-latch-parts.md)). BAV99 clamp + 1k + 10 nF as before (Hayes Ch5 Fig 5.6 p33).
- **Solenoid supply and driver** (new, right-hand side of the sheet), see below.
- **J3 SOL_LATCH**, JST-PH 4-pin to the solenoid and latch switch through the bulkhead:
  **1 SOL- (`SOL_N`), 2 SOL+ (`V_CAP`), 3 GND, 4 latch switch** (closed to GND = latched). 4 pins, so it
  cannot take the 2-pin battery lead. This order matters: SOL- must never sit beside GND, because a short
  there fires the coil with no command, and LATCH must never sit beside SOL+. A 3-4 short reads "latched".
- **Charger:** R7 is 3.3k for 303 mA, the same as the transmitter since its v0.2.
- **Regulator mode:** solder link JP1 on the back sets U3's MODE pin. It comes bridged to GND (power-save,
  best battery life). If supply ripple hurts the radio, cut it and bridge the other side to 3V3.
- `USB_DET` moved from IO5 to IO2 (still an RTC pin, so USB-in can still wake the chip).
- Spare header J4: IO2 replaced by IO15.
- Library is a copy of `../Scotch/lib` (so `${KIPRJMOD}/lib/3d` model paths work). Keep the two in step.
- Datasheets stay in [`../Scotch/reference`](../../hardware/Scotch/reference/README.md): one for every part on this board, plus the solenoid,
  latch switch, antenna and cable.

The board is laid out (v0.2, 2026-12-22), see [Layout](#layout-v02-2026-12-22). The full schematic and PCB
review is in [`../reviews`](solenoid-receiver-board-review-2026-12-22.pdf). Its fixes are in v0.2;
[what is left](#before-ordering-and-at-bring-up) is listed at the end. Every part has an `LCSC` field for JLCPCB
assembly, see [Ordering from JLCPCB](#ordering-from-jlcpcb-parts-reviewed-2026-12-22).

## Pin map changes from the transmitter

| ESP32 pin | Transmitter | Receiver |
|---|---|---|
| IO2 | spare (J4) | `USB_DET` |
| IO4 | ARM | `SOL_ARM` (U6 ON: power the boost) |
| IO5 | USB_DET | `LATCH_SW` |
| IO6 | FIRE | `SOL_FIRE` (Q2 gate) |
| IO15 | EPD_CS | spare (J4) |
| IO16 | EPD_DC | `CAP_ADC` (ADC2_CH5; ADC2 is fine because the radio is LoRa, not Wi-Fi) |
| IO17, IO18 | EPD_RST, EPD_BUSY | not connected |

Everything else (LoRa SPI, USB, LEDs, battery sense, power path, power switch, test pads) is unchanged.

Review fixes (2026-12-22), same on both boards: R8 100k -> 10k and C25 10 nF -> 220 nF so unplugging USB
doesn't reset the board on a low cell; LEDs at 8-9 mA (R14/R15 150R) with a brighter green (APT1608CGCK).

## Solenoid supply and driver

```
V_SYS -> U6 TPS22917 (soft start) -> BOOST_IN -> U7 TPS61040 + L2 10 uH + D7 -> V_CAP 19.7 V
V_CAP -> C18 1 uF + C19 1000 uF -> J3.1 coil J3.2 -> Q2 AO3400A -> GND, D6 flyback across the coil
```

| Part | Value | Why |
|---|---|---|
| U6 TPS22917DBVR | CT C14 22 nF to VIN, QOD to VOUT through R35 100R | The TPS61040 has a DC path VIN -> L -> D -> VOUT even when disabled (SLVS413L 6.3.3), so without U6 C19 would sit on the cell and leak. U6 is 10 nA off. CT = 1900 / 0.086 mV/us (eq 5-6) slews BOOST_IN at about 86 V/s, so C19 pre-charges at about 90 mA instead of amps that would sag the cell |
| U7 TPS61040DBVR | EN tied to VIN | Runs whenever U6 is on. TI Fig 7-1 values |
| R19 / R20 | 1.5M / 100k | VOUT = 1.233 x (1 + 15) = 19.7 V (eq 5; TI: R2 <= 200k, R1 <= 2.2M) |
| C17 | 22 pF | Feed-forward across R19, as Fig 7-1 |
| L2 | ANR3015T100M 10 uH (APV) | Saturates at 730 mA or more, above the 450 mA max switch limit. Same 3 x 3 mm footprint as the Taiyo Yuden NR3015T100M it replaces (none in stock at JLCPCB) |
| D7 | B5819W | 40 V 1 A Schottky, SOD-123. TI's own pick is the MBR0530 (30 V 0.5 A) |
| C16 / C18 | 4.7 uF / 1 uF 50 V X7R 1206 (CL31B105KBHNNNE) | TI CIN and COUT (Table 7-3) |
| C19 | 1000 uF 25 V Panasonic EEE-FT1E102UP, 10 x 10.2 mm, 60 mOhm | 0.19 J store, as in the latch README drive table. KiCad CP_Elec_10x10 footprint, checked against Panasonic's size G drawing: the leads reach 2.3 to 5.8 mm from centre, the pads 2.0 to 6.0 mm |
| Q2 | AO3400A | 30 V; 48 mOhm max at VGS 2.5 V, so 3.3 V gate drive is fine to 2 A |
| R33 / R34 | 100 R / 100k | Gate resistor; pull-down holds Q2 off through boot |
| D6 | STPS1H100A | Flyback, same part as D2 |
| R21 / R22 / C20 | 1M / 100k / 10 nF | `CAP_ADC` = V_CAP / 11: 19.7 V reads 1.79 V. |
| R36 | 10k | Bleeds C19 after disarm: 19.7 V to under 5 V in about 14 s and under 1 V in about 30 s (tau about 10 s). Costs 2 mA / 39 mW, only while armed. Without it C19 only drained through R19-R22 (tau about 11 min) |
| TP12 | V_CAP | Multimeter check: about 19.7 V when armed, under 1 V about 30 s after disarm |

Peak current into the 12 V 40 Ohm solenoid (Adafruit 412) is about 0.5 A. Q2, D6 and the JST-PH contacts
(2 A) also cover a larger coil down to about 10 Ohm at 20 V.

**Firmware:** build `receiver_board`. It is for this board only, never the [servo board](../../hardware/ReceiverServo/README.md). It compiles for
the ESP32 but has not been run on a board yet. Flash it with `pio run -e receiver_board -t upload`.

- ARM drives `SOL_ARM` (IO4) high. The receiver answers "armed" only once `CAP_ADC` passes 1.6 V (V_CAP 17.6 V).
  Over 1 s without charging is a fault, which also catches a shorted coil wire or a failed Q2.
- It then pauses `SOL_ARM` until V_CAP sags to 18.2 V, so the boost is off about three quarters of the time while the
  radio listens (calculated).
- It disarms if `CAP_ADC` passes 2.1 V (V_CAP 23 V), in case R19 fails open. C19 is rated 25 V.
- FIRE is ignored unless armed and charged, then pulses `SOL_FIRE` (IO6) for 80 ms.
- After a disarm the receiver reports the capacitor as live until it is under 1.5 V, about 26 s, and keeps the red
  LED on until then. Treat it as live for 30 s. The transmitter shows FAULT if the supply fails and LIVE while the capacitor drains.
- Green LED: blips every 5 s when holding, steady when armed, flashes slowly when released, flashes fast when the unit has no ID.
  `s` on the serial console prints the capacitor voltage and the latch switch.
- Never enable the ESP32's pull-ups on IO4 or IO6: that alone turns the supply and the coil driver on. Every build
  checks which board it is on first and stops on the wrong one.

Both GPIOs have pull-downs, so nothing moves during reset.

**Standby draw of the new block:** about 10 nA (U6 off) + 1 mA through R16 while latched (24 mAh a day).

The [phone page](../../dashboard/README.md) doesn't show the FAULT and LIVE warnings yet.

## Is the solenoid strong enough?

**This section applies only if the solenoid latch is kept.** At the 400 N release target (raised from 300 N on 2026-12-23) the calculated margin is about **1.7x** as designed,
but only about **1.0x** in the worst case (coil at 60 C, dry sear pin, pawl tip bearing at the edge of its notch). So the sear needs an easier trip before this board and latch are built.

The sear in the latch (`mechanical/latch`) needs 1.7 N at the first push, with a 1.4 mm gap, but the need rises to about 4.1 N just before it trips.
The Adafruit 412 is a Chaocheng TAU0730TM-14. Its [datasheet](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_datasheet.pdf) gives about 0.5 N at 4 mm
and at least 5 N closed, at 12 V. A curve through those two points gives 1.6 N at 1.4 mm on 12 V, and about 4.4 N on the 19.7 V dump, rising to about 7.2 N
where the sear trips. The most line load it should release is about 700 N, or about 410 to 420 N
in the worst case.
On 12 V alone it would release only about 250 N, so the 19.7 V supply is needed.

These are estimates. **Measure the pull on the bench before ordering:** at a 1.4 mm gap on the 19.7 V dump, a cold coil needs about 2.8 N to release 400 N with a dry sear pin, and about 4.3 N to cover the worst case. The calculation expects 4.4 N. Then try a real release at 400 N with a warm coil.

The [drawing](../../hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_drawing.pdf) gives a 29.7 x 17 x 14 mm frame, 51.9 mm long over the
plunger, and the box model now has it at that size. The datasheet rates
it for -5 to 60 C, half-time duty and 50,000 cycles.

## Layout, v0.2 (2026-12-22)

69 x 38.5 mm, 1.6 mm, 4 layers (F signal + GND pour, In1 solid GND, In2 3V3 plane, B signal + GND pour,
as Hayes Table 13.2 p109), JLCPCB stackup JLC04161H-7628, set in the board file. KiCad
10.0.9 DRC: **0 errors, 0 unconnected**, matches the schematic. All parts are on the back-lid side except SW1, JP1 and the test pads. Its outline fits the latch box's dry bay. The [box model](solenoid-latch.md) has
this board's mounts, light pipes and USB opening since 2026-12-23. In latch coordinates
x = 136 - x_latch and y = 124.5 - y_latch.

![top](../../hardware/Receiver/docs/layout/receiver-top-3d.png)
![bottom](../../hardware/Receiver/docs/layout/receiver-bottom-3d.png)
![copper](../../hardware/Receiver/docs/layout/receiver-copper-front-back.png)

**Mechanical**
- 10 mm hole round the catch pin's rear boss at (136, 124.5). Corner notches let the board pass the four
  back-lid screw bosses on the way in; the bottom-left one is bigger, for the solenoid and latch wires.
- Two M2 screws (3.8 mm cap heads) at (142.3, 136.6) and (153.85, 119.85), and a 2.2 mm hole at (103.5, 128.8) for a printed peg
  (no metal there, it is beside the ESP32 antenna). They are not in the schematic: leave "Delete footprints
  with no symbols" unticked in F8.
- The second screw is 5.6 mm from the hook pin's hole in the bulkhead, which leaves about 2 mm of wall beside a 3.2 mm
  insert hole.
- Stack: 2.5 mm standoffs, board, 8 mm for parts and cable plugs, then the battery. The mated JST-PH plugs (J3, J5) take
  all 8 mm (usual figure, measure a real plug) and sit under the battery, so the box leaves them 4.6 mm to the battery for the wires. C19 is 10.2 mm tall and
  stands beside the battery at the USB end.
- Leave the J4 spare-pin header unfitted in the box: with pins fitted it is taller than the 8 mm.
- USB-C centre at y 125.2 (y_latch -0.7), on the right edge in KiCad (the left wall in the latch drawings, which is the floor as the box hangs, so the port faces down). Its shell reaches
  x 170.07, 0.57 mm past the board edge, so the box opening must clear the shell.
- **Bond C19 to the board with neutral-cure silicone** at assembly. It is a 10 mm can on two solder pads, in a unit
  that gets dropped. The note is on the F.Fab layer.
- D3 (red) and D4 (green) sit side by side, 3 mm apart, beside C19, for the two 2 mm light pipes in the back lid.
- **Neither button is fitted.** SW1 (RST) is 5.0 mm tall and the gap behind the board is 2.5 mm. SW2 (BOOT) is out of stock at
  JLCPCB, and flashing over USB does not need it. TP9 to GND resets the chip, and so does the power switch. TP10 to GND while
  switching on forces the bootloader.

**Electrical**
- **Buck-boost (TI SLVSEU9D):** C4, L1 and C5 within 2.2 mm, hand-routed as on the transmitter. AGND, R3 and the FB
  node are a quiet island joined to GND at the IC (Hayes Ch 9 p77). Five vias from C5 to the 3V3 plane.
- **USB:** D+/D- side by side on the top layer over GND for the whole run, no vias, 49.0 and 47.5 mm to R26/R27.
  Longer than the transmitter's because the port and the ESP32 antenna are at opposite ends; still under the
  ~110 mm full-speed limit (Hayes eq 14.1 p116). U5 is 2.9 mm from J2 (Hayes Fig 5.6 p33).
- **Coil and capacitor:** V_CAP 0.8 mm, SOL_N 1.0 mm, GND vias on both returns: five at C19, three at
  Q2's source. R36 (bleed) is beside C19. D6 and Q2 are beside J3.
- **20 V boost (TI SLVS413L p18):** D7 is 0.5 mm and L2 0.9 mm from U7's switch pin, C18 1.2 mm from D7. The switch
  track is 5 mm long and 5 mm from the radio's pads, with a row of ground vias in between.
- **Charger:** C6 and C7 are 0.5 mm from U4, with three GND vias to carry its heat away.
- **ESP32 antenna:** at the left edge with no copper on any layer. The latch's steel pin and solenoid are only
  4-9 mm in front of it, so Bluetooth/Wi-Fi range from the receiver will be poor. The design doesn't use them there.
- **E22:** C9 is 0.4 mm and C8 4.7 mm from supply pin 9. No tracks under the module's body on either outer layer; a
  keep-out area on the back enforces it. The two LED lines cross behind its top pad row, below the GND plane. The
  U.FL socket is about 40 mm from where the antenna cable comes up at the USB end, and the 95 mm CAB.011 reaches with about 25 mm spare.
- **LoRa antenna (TI.08.C.0111, inside the box since 2026-12-22):** it runs along the board's bottom edge, 13.5 mm out from it and about 8 mm
  above it. The pours stay as they are: pulling them back a few millimetres would barely change that distance, and it would cut into the ground
  under the charger, the coil driver and the plugs. Keep the battery, solenoid and switch leads short and out of the antenna's strip.
- 52 part references are hidden because there was no room for them; they are still on F.Fab.

Boost, charger and E22 distances are pad edge to pad edge. Scripts: `hardware/tools/receiver-layout/`.

## Ordering from JLCPCB (parts reviewed 2026-12-22)

Costs and the reason for each part are in the [parts review](https://claude.ai/artifact/EAYFUrN1HQYfMaqZj57ofM): JLCPCB fits every part,
the ESP32 and plugs included, on the Standard service (decided 2026-12-22). **Don't order v0.2 unless the solenoid latch comes back and its pull has been measured**, see
[Before ordering](#before-ordering-and-at-bring-up).

Standard only takes boards of 70 x 70 mm and up, so two receivers are joined in a 75 x 97 mm panel,
[`panel/Receiver-panel.kicad_pcb`](../../hardware/Receiver/panel/Receiver-panel.kicad_pcb). Rails run along the top and bottom, with three alignment marks and three
tooling holes. Each board hangs on tabs drilled with 0.6 mm holes, two along its top edge and two along its bottom edge.

The panel is generated: change `Receiver.kicad_pcb`, then rerun [`hardware/tools/jlcpcb`](../../hardware/tools/jlcpcb/README.md).
KiCad's checks give 0 errors and 0 unconnected on it, and each board's copper is the same as the single board's apart from a trim round the break holes.

**On JLCPCB's order form:**

| Question | Answer |
|---|---|
| Gerber file | [`jlcpcb/gerbers.zip`](../../hardware/Receiver/jlcpcb/gerbers.zip), 4 layers, 75 x 97 mm |
| Delivery format | Panel by Customer, 1 column x 2 rows |
| PCB quantity | 5 panels (the minimum), which is 10 bare boards |
| Board options | 1.6 mm, lead-free HASL, tented vias, regular 0.2 mm outline tolerance, no special stackup or impedance control |
| Order number | Specify position (it is printed over `JLCJLCJLCJLC` on the bottom rail) |
| Assembly | Standard, top side |
| Assembly quantity | It counts panels: 2 panels make 4 receivers, 5 make 10 |
| Edge rails, alignment marks and tooling holes | Added by customer |
| Confirm parts placement | Yes ([US$0.45](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype)), JLCPCB then shows its placement for approval first |
| Parts list and placement | [`jlcpcb/bom.csv`](../../hardware/Receiver/jlcpcb/bom.csv) and [`jlcpcb/cpl.csv`](../../hardware/Receiver/jlcpcb/cpl.csv). Choose "Complete File", because they list both boards: `C1` on the first is `C1_2` on the second |

Parts and assembly come to about US$230 for four receivers or US$313 for ten, without bare boards, shipping or GST. The fixed part is
US$25.56 setup, US$8.21 stencil, US$16.42 fixtures and US$1.53 per different part.

**Rotations.** JLCPCB turns each part by its own library drawing, and 13 of ours are drawn differently in KiCad, so `cpl.csv` is corrected
([`jlc-corrections.csv`](../../hardware/tools/jlcpcb/jlc-corrections.csv)). In JLCPCB's preview, still check pin 1 on U1 to U7, D5, Q1 to Q3 and the three plugs, and the
polarity of D1 to D4, D6, D7 and C19.

**Snapping the boards apart.** Bend each tab a little at a time with the parts facing you, holding the board right beside the tab, and file the stubs flush so
the board drops into the box. Do it before plugging anything in.

The small parts were changed to ones JLCPCB stocks as Basic or Preferred, with the same footprints and no copper changes. Before
that, 50 of the 51 different parts were "Extended", four were out of stock and two nearly were.

**Via sizes and tolerances don't add cost.** Every hole is 0.3 mm or bigger, which is JLCPCB's
[standard hole](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra). Tracks are 0.15 mm or wider against a limit of 0.09 mm. There
are about 74,000 holes per square metre, against 150,000 before the drilling surcharge.

`Receiver.kicad_dru` holds JLCPCB's [hole-to-copper limits](https://jlcpcb.com/capabilities/pcb-capabilities): 0.2 mm from unplated holes and 0.3 mm from plated part holes.

Check stock on the day. Still Extended, on purpose: E22, TPS63802 and its Murata inductor, MCP73831, TPS22917, USBLC6-2SC6, L2, C19, the GCT USB socket,
STPS1H100A (its low leakage when hot keeps `USB_DET` honest), the Kingbright green LED (2.1 V, so it is bright from 3.3 V) and R19 (1.5M).

## Before ordering and at bring-up

1. **Before ordering:** order this version only if the pull-out pin is dropped. The servo version is in [`../ReceiverServo`](../../hardware/ReceiverServo/README.md).
2. **Before ordering:** measure the pull of the Adafruit 412 solenoid at a 1.4 mm gap on the
   19.7 V dump. It needs about 2.8 N to release 400 N, and 4.3 N in the worst case; 4.4 N is calculated.
3. **Before ordering:** if the layout changes, re-run `mechanical/latch/board_envelope.py ../../hardware/Receiver/Receiver.kicad_pcb` and check the box again. Measure a mated JST-PH plug:
   the box allows 8 mm over the board, and there is 4.6 mm from the plugs to the battery.
4. **First power-up:** measure the voltage where the board cuts off and comes back (2.96 V and 3.26 V planned). EN leakage
   can raise it by 0.2 V; if so, lower R24 and R23 together.
5. **First power-up:** unplug USB with a cell near 3.5 V and check that the board doesn't reset.
6. **Radio:** compare signal strength and lost packets with `SOL_ARM` on and off at the same distance, in the closed box. While the
   board is sending, also check that the latch reading doesn't flicker: the antenna is beside J3's wires.
7. **Latch switch:** check that `s` on the serial console follows the switch. The D2F-01L is rated for at least 1 mA at
   5 V, and this is 1 mA at 3.3 V.

## Still to do

- A sensor that shows the sear has re-armed. The latch switch reads the catch, so it can't tell. A Hall sensor (DRV5032 class) on
  the sear would also replace the microswitch.
