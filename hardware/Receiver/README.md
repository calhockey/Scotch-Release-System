# Scotch receiver board

KiCad 10 project for the receiver (the unit on the highline that fires the latch solenoid).
It is a copy of the transmitter project in [`../Scotch`](../Scotch/README.md) (Cal, 2026-12-21:
two separate projects), with these changes:

- **Removed:** the e-paper display (J1, its boost L2/Q2/D7-D9 and caps C15-C24, R20, R33 /
  `3V3_EPD`) and the FIRE input half (R18, D6, R19, C14). The transmitter's J3 ARM/FIRE connector is gone.
- **Latch input:** the old ARM input (R16, D5, R17, C13) now reads the latch switch. Net `LATCH_IN`
  at the connector, `LATCH_SW` at IO5. R16 is now 1M so a closed switch (latched, for hours) draws
  3.3 uA instead of 330 uA. BAV99 clamp + 1k + 10 nF as before (Hayes Ch5 Fig 5.6 p33).
- **Solenoid supply and driver** (new, right-hand side of the sheet), see below.
- **J3 SOL_LATCH**, JST-PH 4-pin to the solenoid and latch switch through the bulkhead:
  1 SOL+ (`V_CAP`), 2 SOL- (`SOL_N`), 3 GND, 4 latch switch (closed to GND = latched).
  4 pins, so it cannot take the 2-pin battery lead. **Open safety finding (2026-12-22):** a short between
  pins 2 and 3 fires the coil with no command while C19 is charged. The review recommends swapping pins 1 and 2
  (SOL-, SOL+, GND, LATCH). A 3-4 short reads "latched".
- `USB_DET` moved from IO5 to IO2 (still an RTC pin, so USB-in can still wake the chip).
- Spare header J4: IO2 replaced by IO15.
- Library is a copy of `../Scotch/lib` (so `${KIPRJMOD}/lib/3d` model paths work). Keep the two in step.
- Datasheets stay in [`../Scotch/reference`](../Scotch/reference/README.md); the three new ones are there too.

The board is laid out (first pass, 2026-12-22), see [Layout](#layout-first-pass-2026-12-22).
The full schematic and PCB review is in
[`../reviews`](../reviews/receiver-schematic-and-pcb-review-2026-12-22.pdf); its findings are not applied yet.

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
V_CAP -> C18 1 uF + C19 1000 uF -> J3.1 coil J3.2 -> Q2 DMN3404L -> GND, D6 flyback across the coil
```

| Part | Value | Why |
|---|---|---|
| U6 TPS22917DBVR | CT C14 22 nF to VIN, QOD to VOUT through R35 100R | The TPS61040 has a DC path VIN -> L -> D -> VOUT even when disabled (SLVS413L 6.3.3), so without U6 C19 would sit on the cell and leak. U6 is 10 nA off. CT = 1900 / 0.086 mV/us (eq 5-6) slews BOOST_IN at about 86 V/s, so C19 pre-charges at about 90 mA instead of amps that would sag the cell |
| U7 TPS61040DBVR | EN tied to VIN | Runs whenever U6 is on. TI Fig 7-1 values |
| R19 / R20 | 1.5M / 100k | VOUT = 1.233 x (1 + 15) = 19.7 V (eq 5; TI: R2 <= 200k, R1 <= 2.2M) |
| C17 | 22 pF | Feed-forward across R19, as Fig 7-1 |
| L2 | NR3015T100M 10 uH | 710 mA rating > 450 mA max switch limit. Same footprint as the transmitter's e-paper inductor |
| D7 | MBR0530 | TI's own pick, 30 V 0.5 A |
| C16 / C18 | 4.7 uF / 1 uF 35 V 1206 | TI CIN and COUT (Table 7-3) |
| C19 | 1000 uF 25 V Panasonic EEE-FT1E102UP, 10 x 10.2 mm, 60 mOhm | 0.19 J store, as in the latch README drive table. KiCad CP_Elec_10x10 footprint; check against Panasonic size G at layout |
| Q2 | DMN3404L-7 | 30 V; 82 mOhm max at VGS 3 V (DS31787), so 3.3 V gate drive is fine to 2 A |
| R33 / R34 | 100 R / 100k | Gate resistor; pull-down holds Q2 off through boot |
| D6 | STPS1H100A | Flyback, same part as D2 |
| R21 / R22 / C20 | 1M / 100k / 10 nF | `CAP_ADC` = V_CAP / 11: 19.7 V reads 1.79 V. |
| R36 | 10k | Bleeds C19 after disarm: 19.7 V to under 5 V in about 14 s and under 1 V in about 30 s (tau about 10 s). Costs 2 mA / 39 mW, only while armed. Without it C19 only drained through R19-R22 (tau about 11 min) |
| TP12 | V_CAP | Multimeter check: about 19.7 V when armed, under 1 V about 30 s after disarm |

Peak current into the 12 V 40 Ohm JF-0530B is about 0.5 A. Q2, D6 and the JST-PH contacts
(2 A) also cover a larger coil down to about 10 Ohm at 20 V.

**Firmware sequence:** drive `SOL_ARM` (IO4) high, wait until `CAP_ADC` > 1.6 V (V_CAP > 17.6 V,
well under a second), pulse `SOL_FIRE` (IO6) high for 50-100 ms, check `LATCH_SW` went high
(released), then drive `SOL_ARM` low. Both GPIOs have pull-downs, so nothing moves during reset,
and a stray `SOL_FIRE` more than about 30 s after disarm only sees an empty capacitor. Until R36
has drained C19 (about 14 s to 5 V) the stored charge could still move the solenoid, so treat the
receiver as live for 30 s after disarm. This fits the ARM/FIRE
protocol: ARM charges, FIRE dumps.

**Standby draw of the new block:** about 10 nA (U6 off) + 3.3 uA through R16 while latched.

## Is the solenoid strong enough?

By calculation, yes, with the sear-stage latch (chosen 2026-12-21, `mechanical/latch`): the sear needs
1.7 to 2.0 N at a 1.4 mm gap with 300 N on the line, and the JF-0530B gives about 5.6 N there on the
19.7 V dump. Measure it on the bench before ordering. The earlier direct-drive pawl needed about 10.6 N
and would not have worked with this solenoid.

## Layout, first pass (2026-12-22)

69 x 38.5 mm, 1.6 mm, 4 layers (F signal + GND pour, In1 solid GND, In2 3V3 plane, B signal + GND pour,
as Hayes Table 13.2 p109). KiCad 10.0.9 DRC: **0 errors, 0 unconnected**. All parts are on the back-lid
side except SW1 and the test pads. It fits the latch box's dry bay with `SETBACK = 0` (`mechanical/latch`),
so x = 136 - x_latch and y = 124.5 - y_latch.

![top](docs/layout/receiver-top-3d.png)
![bottom](docs/layout/receiver-bottom-3d.png)
![copper](docs/layout/receiver-copper-front-back.png)

**Mechanical**
- 10 mm hole round the catch pin's rear boss at (136, 124.5). Corner notches let the board pass the four
  back-lid screw bosses on the way in; the bottom-left one is bigger, for the solenoid and latch wires.
- Two M2 screws (3.8 mm cap heads) at (142.3, 136.6) and (153.85, 119.85), and a 2.2 mm hole at (103.5, 128.8) for a printed peg
  (no metal there, it is beside the ESP32 antenna). They are not in the schematic: leave "Delete footprints
  with no symbols" unticked in F8.
- The second screw is 5.6 mm from the hook pin's hole in the bulkhead, which leaves about 2 mm of wall beside a 3.2 mm
  insert hole.
- Stack: 2.5 mm standoffs, board, 8 mm for parts and cable plugs, then the battery. The mated JST-PH plugs (J3, J5) take
  all 8 mm (usual figure, measure a real plug) and sit under the battery, so the dry bay should be 1.5-2 mm deeper than `SETBACK = 0`. C19 is 10.2 mm tall and
  stands beside the battery at the USB end.
- Leave the J4 spare-pin header unfitted in the box: with pins fitted it is taller than the 8 mm.
- USB-C centre at y 125.2 (y_latch -0.7), on the right edge in KiCad (the box's left wall).
- **Leave SW1 (RST) unfitted.** The front had room for one button. The EVQPNF05M is 5.0 mm tall and the gap behind
  the board is 2.5 mm. Its pads and TP9 still reset the chip, and so does the power switch.

**Electrical**
- **Buck-boost (TI SLVSEU9D):** C4, L1 and C5 within 2.2 mm, hand-routed as on the transmitter. AGND, R3 and the FB
  node are a quiet island joined to GND at the IC (Hayes Ch 9 p77). Four vias from C5 to the 3V3 plane.
- **USB:** D+/D- side by side on the top layer over GND for the whole run, no vias, 49.0 and 47.5 mm to R26/R27.
  Longer than the transmitter's because the port and the ESP32 antenna are at opposite ends; still under the
  ~110 mm full-speed limit (Hayes eq 14.1 p116). U5 is 2.9 mm from J2 (Hayes Fig 5.6 p33).
- **Coil and capacitor:** V_CAP 0.8 mm, SOL_N 1.0 mm, six vias on C19's and Q2's return into the GND plane. R36
  (bleed) is beside C19. D6 and Q2 are beside J3.
- **ESP32 antenna:** at the left edge with no copper on any layer. The latch's steel pin and solenoid are only
  4-9 mm in front of it, so Bluetooth/Wi-Fi range from the receiver will be poor. The design doesn't use them there.
- **E22:** no tracks under it on the top layer; GND vias and four signal vias sit just inside the pad rows. Two LED
  lines cross under its edge on the back, below the GND plane. The U.FL socket is at the corner nearest the SMA.

**Accepted for this pass**
- C9 (100 nF) is 5.8 mm from the E22 supply pin, C6 5.6 mm and C7 6.3 mm from the charger. The transmitter's are closer.
- The solenoid boost loop is looser than TI's drawing (D7 5.6 mm from U7, C18 4.2 mm from D7). It runs the whole
  time the unit is armed (R36 loads it), 3.7 mm from the radio's pads: finding 3 of the review.
- 52 part references are hidden because there was no room for them; they are still on F.Fab.
- SPI_SCK, SPI_MOSI and NSS run 0.4 mm apart for about 7 mm past the catch hole (3W would be 0.6 mm, Hayes Ch 12 p100).

**Before ordering:** measure the solenoid force on the 19.7 V dump (5.6 N is calculated), measure the CAB.011
bulkhead, and check C19's footprint against Panasonic size G. Scripts: `hardware/tools/receiver-layout/`.

## Still to do

- Optional: Hall switch (DRV5032) instead of the microswitch, per the latch README.
