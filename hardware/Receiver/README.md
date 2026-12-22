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
  4 pins, so it cannot take the 2-pin battery lead. Adjacent-pin shorts are harmless: 2-3 just
  fires the coil, 3-4 reads "latched".
- `USB_DET` moved from IO5 to IO2 (still an RTC pin, so USB-in can still wake the chip).
- Spare header J4: IO2 replaced by IO15.
- Library is a copy of `../Scotch/lib` (so `${KIPRJMOD}/lib/3d` model paths work). Keep the two in step.
- Datasheets stay in [`../Scotch/reference`](../Scotch/reference/README.md); the three new ones are there too.

No PCB yet: open the project and press F8 (Update PCB from Schematic) to start the layout.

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

Not as the latch is modelled today (2026-12-21, `mechanical/latch/README.md` section 2): the
direct-drive pawl needs about 10.6 N at the tail at 300 N line load with a 5.2 mm stroke, and
the JF-0530B gives about 1.5 N there even with this 20 V dump. Options: add the sear stage
(needs 0.46 N at 1.5 mm stroke, 2 N available at 12 V) or fit a much bigger solenoid. The board
drives either.

## Still to do

- Layout (read `pcb-layout-checklist` reminders: keep the boost loop U7/L2/D7/C18 tight, return
  Q2/C19/J3 coil current straight to the ground plane away from the E22 and the ESP32 ADC pins).
- Mounting holes for the receiver enclosure.
- Optional: Hall switch (DRV5032) instead of the microswitch, per the latch README.
