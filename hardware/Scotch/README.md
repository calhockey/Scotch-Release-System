# Transmitter board: design notes

This is the **transmitter** board (the handheld remote with ARM, FIRE and an e-paper screen). The folder and project are called `Scotch` for historical reasons. The [**receiver**](../ReceiverServo/README.md) board, which hangs on the curtain line and drives the release, is a separate KiCad project (Cal, 2026-12-21). Both share the same core: ESP32-S3, E22, power and USB.

**Status (2026-12-25):** board v0.3, laid out (52 × 84 mm, 4 layers), with JLCPCB order files ready. A second review against Hayes' further readings found two faults in v0.2 (see [`STATUS.md`](STATUS.md)); v0.3 fixes them. **Don't order from v0.2 files.** Not ordered or built.

- KiCad 10 project: `Scotch.kicad_pro` / `.kicad_sch` / `.kicad_pcb`
- Project libraries: `lib/Scotch.kicad_sym` and `lib/Scotch.pretty`, loaded through `${KIPRJMOD}` so the project opens on any clone
- What is left to do, layout rules and the e-paper check: [`STATUS.md`](STATUS.md). Every earlier change is in the [change log](../../docs/development-appendix/transmitter-board-log.md)
- Reviews: [schematic and layout, board v0.2](../reviews/transmitter-schematic-and-pcb-review-2026-12-22.pdf), then [against Hayes and his further readings, board v0.3](../reviews/transmitter-further-readings-review-2026-12-25.pdf)
- Case: [`mechanical/transmitter`](../../mechanical/transmitter/README.md)
- JLCPCB order files: [Ordering from JLCPCB](#ordering-from-jlcpcb-2026-12-22)
- Power path sketch: [`docs/power_path.png`](docs/power_path.png)
- Datasheets and the ENCE461 notes: [`reference/`](reference/README.md)

Design advice here cites Dr Michael P. Hayes, *ENCE461 Embedded Systems II: High-Speed Digital Design* (v62), as "Hayes Ch n, p".

## Requirements

| Requirement | Where it comes from |
|---|---|
| LoRa link aimed at about 5 km line of sight | Lines of 1 km+ expected; the farthest receiver is about one line length from the transmitter |
| Receiver lasts at least a week per charge while listening | Comms design goal 3 |
| Fail-secure: no release on boot, brownout or flat battery | Comms design anti-goals |
| Flash, serial monitor and charge over one USB-C port | Cal, 2026-12-19 |
| Serial monitor over USB works with no battery fitted | Cal, 2026-12-19 |
| Fits in a small 3D-printed plastic box | Enclosure decision below |
| Same firmware radio code as the [Heltec prototype](../../docs/development-appendix/heltec-prototype.md) | Keeps `lib/link` unchanged |

## Architecture

```
USB-C ──USBLC6── VBUS ──┬── MCP73831 charger ── V_BATT (1S LiPo)
                        │                          │
                        └── Schottky ──┬───────────┘ P-FET (on when USB is out)
                                       │
                                     V_SYS ── TPS63802 buck-boost ── 3V3
                                                                      ├── ESP32-S3-WROOM-1
                                                                      ├── E22-900M22S (SX1262)
                                                                      └── LEDs, e-paper (transmitter)
```

## Decisions and why

| Block | Choice | Why | Decided |
|---|---|---|---|
| MCU | ESP32-S3-WROOM-1 (PCB antenna) | Cal used it on the FYP board; same chip family as the Heltec; native USB. MINI-1 is smaller but WROOM is familiar. WROOM-2 rejected (octal PSRAM takes GPIOs) | 2026-12-19 |
| Radio | Ebyte E22-900M22S | SX1262 like the Heltec, 22 dBm, cheap, on LCSC. Antenna through the module's IPX connector so no 50 Ω trace is needed on the board; ANT pin 21 is soldered but unrouted (a trace would be a stub, Hayes Ch 15 p123) | 2026-12-19 |
| 3.3 V supply | TI TPS63802 buck-boost, fed from V_SYS | Holds 3.3 V to a nearly flat cell (an LDO such as the TLV775 drops out below about 3.6 V at 500 mA) and gives about 2 A of headroom for radio and Wi-Fi peaks. Cal chose it over the LDO | 2026-12-19 |
| Charger | Microchip MCP73831T-2ACI/OT, PROG 3.3 k (about 300 mA) | Single-cell, SOT-23-5, stock KiCad part. 3.3 k (2.2 k before v0.2) matches the receiver, charges the cell at 0.2 C in about 5 to 6 hours and roughly cuts the charger's heat by a third. Charge LED from VBUS (on while charging) | 2026-12-19, current changed 2026-12-23 |
| Power path | VBUS through a 1 A low-leakage Schottky (STPS1H100A) to V_SYS; P-FET (AO3401A since 2026-12-22) with S on V_SYS, D on V_BATT, gate on VBUS with 680 Ω to GND (10 k before v0.3) | Board runs from USB with no battery, and the charger is not loaded by the system while charging. Body diode must point from V_BATT to V_SYS, otherwise USB charges the cell around the charger. On battery the ESP32's own USB pull-up on D+ feeds VBUS through the USBLC6; 680 Ω holds VBUS near 0.8 V so the P-FET stays fully on (onsemi AND8230 p6) | 2026-12-19, wiring fixed 2026-12-21 |
| Battery | 1S LiPo 1500 mAh 3.7 V with protection PCB, same cell as the receivers (Cal, 2026-12-21) on J5 (JST-PH 2-pin, pin 1 = BAT+), Q3 P-FET reverse-polarity protection | Awake time dominates, not the screen. Margin for multi-day use and cold | 2026-12-21 |
| On/off | SPST panel switch in the housing on J6 (JST-ZH 2-pin): V_SYS via 200 k to the switch, back via 1 k to TPS63802 EN, 100 k pull-down + 4.7 µF at EN (also a 3.01 V low-battery cutoff, 3.31 V restart). The 4.7 µF rides through about 70 ms of switch bounce, and switching on takes about half a second to a second | Reached without opening the case, true off for transport at a few uA, switch carries only uA (about 14 uA while on), charging still works when off. JST-ZH so it can't be confused with the JST-PH battery lead | 2026-12-21 (Cal) |
| USB | USB-C 16P (GCT USB4105), CC1 and CC2 each 5.1 k to GND, SBU no-connect, USBLC6-2SC6 at the connector | Native USB on IO19/IO20 for flashing and serial. Separate CC resistors so C-to-C chargers supply 5 V. TVS at the connector for an external cable (Hayes Ch 5 Fig 5.7, p33) | 2026-12-19 |
| Boot / reset | BOOT button on IO0 with 10 k pull-up; RESET on EN with 10 k / 1 µF | Carried over from the FYP (Hayes Ch 1, p7) | 2026-12-19 |
| Battery sense | 1 M / 1 M divider from V_BATT to IO1 (ADC1_CH0), 100 nF at the pin | About 2 µA drain. IO1 matches the Heltec firmware. PG on the TPS63802 is not a charge indicator and is left unconnected | 2026-12-19 |
| Indicators | Green LED IO21, red LED IO38 (Hayes eq 6.2, p45) | Instant daylight feedback on both units. Red only ever means live (armed or firing). Raised to about 8-9 mA on 2026-12-22 so they show in daylight | 2026-12-19 |
| Transmitter screen | Good Display GDEM0154D67WT, 1.54" 200 × 200 e-paper, SSD1681 driver | −25 to 50 °C (the standard panel stops at 0 °C), about US$5.40, holds its image with no power, 0.3 s partial refresh. Needs Good Display's small boost circuit (47 µH, Si1308EDL, 3 × MBR0530, 25 V and 50 V caps) | 2026-12-19 |
| Receiver screen | None | Cal, 2026-12-19 | 2026-12-19 |
| Off-board switches | ARM and FIRE each get a 3.3 k pull-up, a clamp at the connector with 100 pF and 100 nF beside it, and a 1 k series resistor with 10 nF at the pin | Hayes Ch 5 Fig 5.6, p33; TI SLYA014 p23 (100 pF, so the clamp can't rectify the radio signal); onsemi AND8230 p4 (100 nF) | 2026-12-19 |

### Enclosure and antennas

The boxes are 3D printed, most likely in **light-coloured PETG** (Cal, 2026-12-22; ASA also works), not metal and not carbon-filled (carbon fill is conductive and detunes antennas).

Both units use the same antenna, a **54 mm Taoglas TI.08.C.0111 stub** (Cal, 2026-12-23), on a Taoglas CAB.011 cable from the E22's IPX socket to an SMA bulkhead. On the transmitter it screws onto the socket on the case's top face. On the receiver it sits inside the box.

### Link budget

Over flat ground the 5 km path loses about 135 dB (transmitter at 1.5 m, receiver at 3 m), because the ground reflection matters more than the 106 dB of free-space loss. With 22 dBm out, about −129 dBm sensitivity at SF9 / 125 kHz, and stubs at both ends with one inside a box, only about 1 to 8 dB is left at 5 km. Keeping 10 dB spare gives an estimated 3 to 4.5 km at SF9 and about 5 km at SF10 to SF12. **None of this is measured.** The working is summarised in the [main README](../../README.md#radio-link-budget). The E22's 22 dBm stays under the LIPD 28 dBm conducted limit.

## Pin map

Checked against the ESP32-S3-WROOM-1 datasheet v1.8, Table 3-1, and the Ebyte E22 manual §3.

**Both units**

| Signal | GPIO | Module pin | Notes |
|---|---|---|---|
| 3V3 | – | 2 | 22 µF + 100 nF at the pin (Hayes Ch 10, p85) |
| GND | – | 1, 40, 41 | 41 is the EPAD; several vias to the plane |
| EN (reset) | EN | 3 | 10 k / 1 µF + RESET button |
| BOOT | IO0 | 27 | Strapping pin, button to GND, 10 k pull-up |
| USB_D− | IO19 | 13 | Via USBLC6-2SC6 at the connector, R27 0R at the pin |
| USB_D+ | IO20 | 14 | Via USBLC6-2SC6 at the connector, R26 0R at the pin |
| VBUS | – | – | To the charger and the Schottky to V_SYS, not to an MCU pin |
| CC1 / CC2 | – | – | Each 5.1 k to GND |
| BATT_ADC | IO1 | 39 | 1 M / 1 M divider + 100 nF |
| LORA_NSS | IO8 | 12 | 10 k pull-up so the radio ignores the bus during boot |
| SPI_SCK | IO9 | 17 | Shared by the E22 and the e-paper; R28 33R source termination at the pin (Hayes Ch16 p139) |
| SPI_MOSI | IO10 | 18 | Shared by the E22 and the e-paper; R29 33R source termination at the pin |
| SPI_MISO | IO11 | 19 | E22 only (the e-paper is write-only) |
| LORA_RST | IO12 | 20 | |
| LORA_BUSY | IO13 | 21 | |
| LORA_DIO1 | IO14 | 22 | IRQ; RTC GPIO, so it can wake the ESP32 from deep sleep |
| LORA_RXEN | IO7 | 7 | Firmware drives it high while listening |
| LORA_TXEN | – | – | Tied to the E22's DIO2 on the module side (Ebyte §4.1) |
| LED_GREEN | IO21 | 23 | 150 Ω, Kingbright APT1608CGCK (50 mcd at 20 mA, Vf about 2.1 V), about 8 mA for daylight |
| LED_RED | IO38 | 31 | 150 Ω, Kento KT-0603R (Kingbright APT1608SURCK before 2026-12-22), about 9 mA for daylight. GPIO drives high to light, Hayes Fig 6.16 / eq 6.2 p45 |

The receiver uses some pins differently, see [its pin map](../ReceiverServo/README.md#pins-only-this-board-uses).

**Transmitter only**

| Signal | GPIO | Module pin | Notes |
|---|---|---|---|
| ARM | IO4 | 4 | Toggle to GND on J3 pin 1 (net ARM_SW): 3.3 k pull-up, BAV99 clamp with 100 pF, 1 k series, 10 nF at the pin (Hayes Fig 5.6 p33) |
| FIRE | IO6 | 6 | Push button to GND on J3 pin 2 (net FIRE_SW), same protection as ARM |
| EPD_CS | IO15 | 8 | 10 k pull-up |
| EPD_DC | IO16 | 9 | |
| EPD_RST | IO17 | 10 | |
| EPD_BUSY | IO18 | 11 | |
| EPD_SCLK / EPD_SDI | IO9 / IO10 | 17 / 18 | SPI_SCK / SPI_MOSI, shared with the E22 |
| USB_DET | IO5 | 5 | VBUS through R30 510 k / R31 1 M: HIGH (about 3.3 V) when USB is plugged in, about 0.55 V on battery. RTC GPIO, so it can wake the chip. No internal pull on this pin. R30 limits current into IO5 to about 9 uA when 3V3 is off (Hayes Ch5 p33) |

**Avoid:** IO3, IO45, IO46 (strapping) and IO35 to IO37 (PSRAM on R8 modules). **Spare (transmitter):** IO2, IO39, IO40, IO41, IO42 and IO47 are brought out to J4, a 1×8 2.54 mm header (3V3, the six GPIOs, GND) for later use. They have no ESD protection, so keep them for internal wiring. IO39 to IO42 are the JTAG pins, which are free because debugging uses USB-JTAG. Still unused: IO48. UART0 (TXD0/RXD0, IO43/IO44) goes to test pads TP1/TP2 (TP3 GND) for recovery. Probe pads TP4-TP11 sit on VBUS, V_SYS, V_BATT, 3V3, PWR_EN, EN, BOOT and GND; 0R links R32 (E22, net 3V3_RF) and R33 (e-paper, net 3V3_EPD) let a multimeter read each block's current.

## Firmware notes for the new board

The build is `transmitter_board` ([how it works](../../README.md#custom-transmitter-board-screen-lights-and-buttons)). It compiles and its logic is tested on a computer, but it has never run on a board. The rules it follows, and what is left:

- Read ARM (IO4) and FIRE (IO6) as plain inputs, never with the ESP32's pull-ups. The board has its own, and on a receiver board those pins switch on the release supply and its driver.
- Don't refresh the screen while the radio is sending or waiting for a reply: the e-paper boost is 4.8 mm from the radio. Compare packet loss with a refresh on and off.
- Take FIRE and ARM readings while the radio is not sending, or confirm them again once it has stopped: the switch wires can pick up the 915 MHz signal. Do the transmit test in [`STATUS.md`](STATUS.md) before trusting the buttons.
- With USB unplugged (IO5 low), the USB pull-up on D+ can be switched off, which saves about 1.2 mA.
- SPI clock at or below 10 MHz (E22 manual §2.3); RadioLib's default 2 MHz is fine.
- `setDio2AsRfSwitch(true)` as on the Heltec, and `lib/board` drives RXEN.
- TCXO at 1.8 V on DIO3. The Ebyte manual does not state it; change it if `begin()` reports a TCXO error.
- The TPS63802 keeps running down to about 1.25 V input, far below a safe LiPo cutoff. The firmware switches off at 3.25 V on BATT_ADC (with ARM off); buy cells with a protection board as a backstop.
- MODE on the TPS63802 is tied to GND through R37 (0 Ω), so it saves power at light load. To try forced PWM, move the 0 Ω link from R37 to R38, the empty pads just right of the PWREN test pad. Never fit both: that shorts 3V3 to GND.
- The MCP73831 has no temperature input, so it will charge below 0 °C. The firmware doesn't warn about that.
- Keep the E22 permanently powered and use its sleep mode rather than switching its supply, to avoid back-driving it through the SPI pins (Hayes Ch 5 §5.4, p33).

## Cost and sourcing

JLCPCB makes and assembles the board, so the parts come from its own stock. Current prices are in the next section.

For hand repairs, buy the ICs and modules (ESP32, E22, TPS63802, MCP73831, inductor) from LCSC, because AliExpress listings for these are often fake or relabelled. Connectors, diodes, LEDs and passives are fine from AliExpress.

## Ordering from JLCPCB (2026-12-22)

JLCPCB fits every part except the J4 header, on the Standard service, as for the [receiver](../ReceiverServo/README.md#ordering-from-jlcpcb).
The e-paper panel, battery, switches, antenna and cable are bought separately and plug in.

Standard only takes boards of 70 x 70 mm and up, so two transmitters sit side by side in a 112 x 102 mm panel,
[`panel/Scotch-panel.kicad_pcb`](panel/Scotch-panel.kicad_pcb), with rails along the top and bottom. It is generated: change `Scotch.kicad_pcb`, then
rerun [`hardware/tools/jlcpcb`](../tools/jlcpcb/README.md). KiCad's checks give 0 errors and 0 unconnected on it, and each board's copper is the
same as the single board's apart from a trim round the break holes.

**Before ordering:** use the order files in this repo as they are now: anything marked v0.1 or v0.2 is an old board with known faults.

**On JLCPCB's order form:**

| Question | Answer |
|---|---|
| Gerber file | [`jlcpcb/gerbers.zip`](jlcpcb/gerbers.zip), 4 layers, 112 x 102 mm |
| Delivery format | Panel by Customer, 2 columns x 1 row |
| PCB quantity | 5 panels (the minimum), which is 10 bare boards |
| Board options | 1.6 mm, lead-free HASL, tented vias, regular 0.2 mm outline tolerance, no special stackup or impedance control |
| Order number | Specify position (it is printed over `JLCJLCJLCJLC` on the bottom rail) |
| Assembly | Standard, top side |
| Assembly quantity | It counts panels: 2 panels make 4 transmitters, 5 make 10 |
| Edge rails, alignment marks and tooling holes | Added by customer |
| Confirm parts placement | Yes (US$0.45), JLCPCB then shows its placement for approval first |
| Parts list and placement | [`jlcpcb/bom.csv`](jlcpcb/bom.csv) and [`jlcpcb/cpl.csv`](jlcpcb/cpl.csv). Choose "Complete File", because they list both boards: `C1` on the first is `C1_2` on the second |

Parts and assembly come to about US$210 for four transmitters or US$300 for ten at 2026-12-22 prices, without bare boards, shipping, GST or the e-paper
panels. The fixed part is US$25.56 setup, US$8.21 stencil, US$16.42 fixtures and US$1.53 for each of the 44 different parts. Check stock on the day. The thinnest
are the ESP32 (769) and the radio module (1,061).

**Rotations.** `cpl.csv` is corrected for the parts JLCPCB draws turned round ([`jlc-corrections.csv`](../tools/jlcpcb/jlc-corrections.csv)). In JLCPCB's preview,
check pin 1 on U1 to U5, Q1 to Q3, D5, D6, J1 and the three plugs, and the polarity of D1 to D4 and D7 to D9. JLCPCB has no drawing of L2, so check it sits on its
pads; it works either way round.

**Snapping the boards apart.** Bend each tab a little at a time with the parts facing you, holding the board right beside the tab, and file the stubs flush.
Do it before plugging anything in.

## Open questions

- Does the e-paper ribbon's fold fit the case comfortably? J1's contact side and pin order are confirmed from the makers' documents ([`STATUS.md`](STATUS.md#e-paper-interface-and-connector-check-2026-12-23)), but no screen has been fitted yet.
- Does unplugging USB with the cell at about 3.5 V leave the board running? Simulated only.
