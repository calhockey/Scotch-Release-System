# Transmitter board: status and change log

KiCad 10 project for the transmitter (the remote: ARM/FIRE + e-paper), built on an ESP32-S3-WROOM-1 and an Ebyte E22-900M22S. Design notes, part choices and the full pin map: [`README.md`](README.md). The receiver is its own project in [`../ReceiverServo`](../ReceiverServo/README.md).

## Where it stands (2026-12-23)
- Board v0.2: schematic, layout (52 x 84 mm, 4 layers), review and JLCPCB order files are done. KiCad's checks give 0 errors and 0 unconnected.
- Nothing has been ordered, built or measured.
- `Scotch.kicad_pcb` is the source of truth. Don't rerun the scripts in `hardware/tools/layout` over it.

## Still to do
- **After ordering, on the bench:** fit the first e-paper screen (fold its ribbon once only, see the last section); unplug USB with the cell at about 3.5 V and check the board doesn't reset; measure the battery cutoff (3.01 V off, 3.31 V on planned); check the LEDs in sunlight; compare packet loss with and without a screen refresh.
- **Firmware:** the `transmitter_board` build is written but has never run on a board, see [`README.md`](README.md#firmware-notes-for-the-new-board).
- In KiCad, "Update PCB from Schematic" must have "Delete footprints with no symbols" unticked, or the four mounting holes go.

**Everything below is a log in the order it happened. Later sections replace earlier ones where they differ.**

## Done in the schematic (transmitter, 2026-12-21)
Sheet is A3.
- ESP32-S3-WROOM-1: 3V3 with 22 uF + 100 nF, EN RC 10k/1 uF + RESET button, BOOT button on IO0 (10k pull-up). Unused GPIOs have no-connect flags.
- E22-900M22S on SPI (NSS IO8 with 10k pull-up, SCK IO9, MOSI IO10, MISO IO11, RST IO12, BUSY IO13, DIO1 IO14, RXEN IO7); DIO2 tied to TXEN; ANT no-connect (IPX antenna). Pin types set from the Ebyte manual pin table.
- SPI nets renamed SPI_SCK / SPI_MOSI / SPI_MISO because the e-paper shares SCK and MOSI.
- USB-C (16P USB2.0): CC1/CC2 each 5.1k to GND, SBU no-connect, USBLC6-2SC6 (U5) on USB_D+/USB_D-/VBUS.
- TPS63802 buck-boost 3V3 from V_SYS; MCP73831 charger; load-sharing power path.
- Power path fix (2026-12-21 review): Q1 DMG2305UX was drawn with S on V_BATT and D on V_SYS, so with USB in, V_SYS (~4.7 V) charged the cell through the body diode and bypassed the MCP73831. Now S = V_SYS, D = V_BATT, G = VBUS (symbol mirrored top to bottom). Pinout 1 = G, 2 = S, 3 = D per Diodes DMG2305UX datasheet.
- Battery connector J5 (added 2026-12-21, was missing): JST-PH 2-pin B2B-PH-K, pin 1 = V_BATT, pin 2 = GND. 1S LiPo with its own protection PCB. Check the lead order before the first plug-in (Q3 was added later the same day for reverse polarity).
- Power switch (Cal chose 2026-12-21: sealed panel switch, replaces the on-board PCM12 SW3): J6 JST-ZH 2-pin (B2B-ZR, deliberately not PH so it can't be swapped with the J5 battery lead) to a sealed SPST toggle/rocker in the housing. V_SYS -> R24 1M -> J6.1; J6.2 -> net PWR_SW -> R25 1k -> PWR_EN (TPS63802 EN); R23 499k pull-down and C25 220 nF at EN (low-battery cutoff 3.0 V off / 3.3 V on). Closed = on (about 2.5 uA through the divider), open = off (about 2-4 uA from the cell: battery divider plus MCP73831 leakage). R24 limits current if the harness shorts; R25 + C25 per Hayes Fig 5.6 p33. USB charging works when off.
- BATT_ADC on IO1: R12/R13 1M 1% divider from V_BATT, C12 100 nF.
- Status LEDs: IO38 -> 150R -> red APT1608SURCK, IO21 -> 150R -> green APT1608CGCK, about 8-9 mA so they show in daylight (Hayes Fig 6.16, eq 6.2 p45).
- ARM (IO4) / FIRE (IO6): J3 JST-PH 3-pin (ARM_SW, FIRE_SW, GND). Each input has a 10k pull-up, BAV99 clamp to the rails at the connector, 1k series and 10 nF at the pin (Hayes Ch 5 Fig 5.6, p33).
- E-paper J1 (GDEM0154D67WT, Jushuo AFC07-S24FCA-00 FPC): CS IO15 (R20 10k pull-up), DC IO16, RST IO17, BUSY IO18, BS1 to GND (4-wire SPI), VCI/VDDIO on 3V3. Caps C15-C21 1uF/25V per Good Display spec section 9.
- E-paper boost per Good Display spec section 9: L2 47 uH (NR3015), Q2 Si1308EDL, R21 1M gate pull-down, R22 2.2R sense, D7 to PREVGH (C22 1uF), C24 4.7uF pump with D8/D9 to PREVGL, C23 4.7uF input. Pinouts checked: Si1308EDL 1=G 2=S 3=D (Vishay p1), BAV99 1=A 2=K 3=common (onsemi), USBLC6 (ST).
- PWR_FLAGs on VBUS, V_SYS and GND.
- Spare GPIO header J4 (1x8 2.54 mm): 3V3, IO2, IO39, IO40, IO41, IO42, IO47, GND (nets SPARE_IOx). No ESD, internal use.

## Parts, footprints and 3D models (2026-12-21)
Every part now has a footprint, a datasheet link and Manufacturer/MPN fields. Resistors are Yageo RC0603FR-07 (0603, 1%). Caps are Murata GRM: 0603 for up to 4.7 uF/25 V on the charger, 0805 for 10 uF, 22 uF and the 4.7 uF/25 V e-paper boost caps (DC bias). D2 is STPS1H100A (SMA, 1 A, low leakage; was 1N5819HW-7, see audit below).
3D models: stock footprints use KiCad's own models. Scotch library footprints got models: E22 (EasyEDA STEP in lib/3d), SOT-23 for DMG2305UX, SOT-23-5 for TLV755. Stand-ins (check fit in the 3D viewer): EVQPNF05M uses SW_SPST_EVQPE1, DFE201612E uses DFE201610P, TPS63802 VSON-HR-10 uses WSON-10 2x3 mm, Jushuo AFC07 FPC uses Hirose FH12-24S (offset 0.25 mm), NR3015 uses APV ANR3015. KiCad has no models for those parts.
Datasheet links not fetched from here (proxy): Murata, Yageo, Kingbright, Taiyo Yuden, JST, Wurth, Panasonic.

## Power budget (2026-12-21, datasheet typicals)
| State | Draw | Source |
|---|---|---|
| Awake, radio listening | 25-45 mA | ESP32-S3 modem-sleep 80 MHz 22-47 mA (WROOM-1 DS v1.8 Table 6-7), E22 RX 6.8 mA |
| LoRa transmit burst | about 120 mA extra | E22 TX 119 mA at 22 dBm (Ebyte manual) |
| E-paper refresh | about 1 mA for 1-3 s | SSD1681 VCI operating current; deep sleep about 1 uA, image held with no power |
| Deep sleep | about 25 uA | ESP32 7-8 uA, E22 sleep 2 uA, TPS63802 Iq 11 uA, divider 2 uA, charger leakage up to 2 uA |
| Switched off (panel switch on J6) | about 2-4 uA | divider + MCP73831 leakage; TPS63802 shutdown 45 nA |
The screen is not the big load; the ESP32 awake time is. Four hours awake is roughly 140-180 mAh.
Cell (Cal, 2026-12-21): 1500 mAh 3.7 V 1S LiPo with protection PCB, same as the receivers. About 22-30 h always awake after 20% cold/ageing derating; days with firmware deep sleep on idle (wake on ARM/FIRE, RTC pins IO4/IO6). Charge at 450 mA (PROG 2.2k) takes about 3.5-4 h. MCP73831 has no thermistor input: do not charge below 0 C.

## Audit 2026-12-21 (ERC 0 errors, 1 warning: Q2 library mismatch only)
Checked every pinout and value against the datasheets in reference/ (ESP32-S3-WROOM-1, E22, TPS63802, MCP73831, USBLC6, DMG2305UX, Si1308EDL, BAV99, MBR0530, GDEM0154D67WT spec section 9, SSD1681). Strapping pins IO0 (pull-up), IO3/IO45/IO46 (floating) are fine; nothing above 3.3 V reaches a GPIO. Changes made:
- D2 1N5819HW -> STPS1H100A. The 1N5819HW leaks 10 uA typ / 50 uA max at 4 V, 25 C and about 1 mA at 100 C (Diodes datasheet). With USB out that current flows from V_SYS back into VBUS and R8, draining the cell and lifting the Q1 gate when warm. STPS1H100A: IR max 4 uA even at 100 V. Costs about 0.2 V more forward drop from USB, which the buck-boost doesn't mind.
- Low-battery cutoff: R24 10k -> 1M, R23 1M -> 499k. TPS63802 EN has a precise threshold (1.1 V rising, 1.0 V falling, SLVSEU9 9.3.2), so 3V3 now turns off below 3.0 V and back on above 3.3 V instead of running the cell down to the protection PCB.
- C20 / C22 (VGL / VGH, about -20 V / +20 V) -> 1 uF 50 V X7R 0805, because a 25 V 0603 X5R keeps only a fraction of its capacitance at 20 V.
- Yageo datasheet link (404) replaced with Mouser's copy.
Charger heat left as is: 455 mA from 5 V is about 0.6-0.9 W in SOT-23-5, so the MCP73831 thermal regulation folds the current back when hot; safe, just slower. PROG 3.3k would give 300 mA.

## Review against Hayes, further reading and datasheets (2026-12-21, Cal asked)
Added:
- Q3 DMG2305UX reverse-polarity P-FET between J5 (net BATT_IN) and V_BATT, gate to GND (the PMOS reverse protection from Cal's FYP). Correct cell: body diode then channel on, conducts both ways so charging works. Reversed cell: off. Limitation: USB with a reversed cell turns Q3 on from the charger side (MCP73831 limits it to 455 mA).
- R28 / R29 33 R source termination on SPI_SCK / SPI_MOSI at the ESP32 (nets SPI_SCK_U1 / SPI_MOSI_U1). Shared clock to two loads; R about Z0 - Ro (Hayes Ch16 p139), and slower edges near the radio (Hayes Ch12 p105; TI SCBA004D caveat is fine because SX1262 and SSD1681 have Schmitt/CMOS inputs at a few ns).
- R26 / R27 0 R on USB D+ / D- at the ESP32 (nets USB_D+_U1 / USB_D-_U1), as in Espressif WROOM-1 datasheet Fig 9-1, for EMI tuning later.
- TP1 UART0_TX, TP2 UART0_RX, TP3 GND test pads (Espressif Fig 9-1 brings UART0 out for download/recovery).
Checked, no change needed:
- Ch1 reset/power: EN 10k / 1 uF matches Espressif's recommendation; IO0 pull-up, IO3/IO45/IO46 floating as allowed (IO45 must not be pulled high on N8).
- Ch4 p28 / Ch5: no input driven above 3.3 V; ARM/FIRE get 1k + BAV99 clamp + 10 nF (Fig 5.6 p33); J6 switch line 1k + 220 nF with 1M feed; USB has USBLC6. E22 and e-paper share the 3V3 rail with the ESP32, so no back-powering through I/O (Ch5 exercises).
- Ch6 eq 6.2: LEDs about 8-9 mA at 150R (changed from 680R on 2026-12-22); charge LED about 6 mA from VBUS (MCP73831 STAT sinks 25 mA max).
- Ch10/11: 100 nF + bulk at every IC (U1 C2/C3, U2 C9/C8, U3 C4/C5 per TI, U4 C7/C6, e-paper per Good Display section 9). VBUS hot-plug capacitance about 10 uF effective (C7 + C4 through D2), at the USB limit; no ferrite bead needed.
- Ch12/13/17: layout items (ground plane under E22, short USB pair, no slots) are in the layout reminders.
- Good Display section 9: every booster part matches; TSCL/TSDA/VPP left open as in the reference circuit and SSD1681 pin table.
Firmware notes from the review: before deep sleep, hold or pull the SPI, EPD and RXEN pins (gpio_hold_en / rtc pulls) so the E22 and SSD1681 inputs do not float near the switching voltage (Hayes Ch4 p28 crowbar current). Put the E22 and SSD1681 into their sleep modes first.
Antenna (chosen since: a 54 mm TI.08.C.0111 on a CAB.011 cable): the E22-900M22S has its own IPEX socket, so pin 21 (stamp-hole ANT) stays no-connect; use an IPEX-to-bulkhead-SMA pigtail through the housing (Ebyte manual: antenna outside any metal case).

## Multimeter-friendly extras (2026-12-21, Cal chose)
- Test pads TP4-TP11 (1.5 mm) on VBUS, V_SYS, V_BATT, 3V3, PWR_EN, EN, BOOT and GND, in a row at the top of the sheet.
- 0R links (0805) to measure each block's current with a multimeter: R32 feeds the E22 (net 3V3_RF, C8/C9 on the module side), R33 feeds the e-paper (net 3V3_EPD: J1 VDDIO/VCI, C16, boost input L2/C23, EPD_CS pull-up R20). Lift the link and put the meter (mA range) across its pads.
- C26 22 uF 10 V X5R 0805 bulk on V_BATT (Hayes Ch11 p92).
- Not added: the Q4 fix for a reversed cell plus USB. With a protected cell it would hold Q3 off whenever the cell's protection has tripped (pack shows about 0 V), so the charger could never wake an over-discharged cell. Check the lead polarity with a multimeter once before first plug-in instead.

## Battery and USB detect (2026-12-21)
- Cell: 803450 3.7 V 1500 mAh LiPo with its own protection PCB (Cal confirmed), so no protection IC on the board. Standard 4.2 V chemistry matches the MCP73831-2 (4.20 V); the cell's protection trips above that (about 4.25-4.3 V).
- USB detect added: VBUS - R30 100 k - USB_DET (IO5) - R31 150 k - GND. 4.5-5.5 V VBUS gives 2.7-3.3 V, above the ESP32 VIH of 0.75 x VDD. Testable with a multimeter: about 3.0 V at R31 with USB in, 0 V without. Adds 20 uA load on VBUS only.

## JLCPCB parts and order files (2026-12-22)
Where this differs from anything above, this section is current. How to order: [`README.md`](README.md#ordering-from-jlcpcb-2026-12-22).
- **Parts:** every fitted part has an `LCSC` field and was in stock at JLCPCB on 2026-12-22. Wherever both boards use the same part, this one now uses the receiver's choice: UNI-ROYAL resistors, Samsung/Yageo/Fenghua capacitors, AO3401A for Q1 and Q3, Nexperia BAV99, Kento red LEDs, USB4105-GF-A-120.
- **Only on this board:** C20/C22 Samsung CL21B105KBFNNNE (1 uF 50 V X7R), C23/C24 CL21A475KAQNNNE (4.7 uF 25 V), and L2 APV ANR3015T470M (47 uH, 440 mA; the NR3015T470M it replaces is 320 mA and out of stock).
- **Battery cutoff:** R4 and R23 are 510k, so 3V3 stays 3.30 V and the cutoff is 2.96 V, back on at 3.26 V.
- **Buttons:** SW1/SW2 are Panasonic EVQPE104K, the same flat push button as before but in stock, 0.7 mm lower (4.3 mm) and lighter to press (1.0 N). Their pads now match Panasonic's drawing (EVQPN datasheet p2): 7.4 mm over the outside, where they were 7.0 mm and the legs can reach 7.2 mm.
- **J4** (spare GPIO header) is marked "do not populate". Solder one in if you need it.
- **Holes:** every via and thermal hole is now drilled 0.3 mm (20 were 0.2 mm), JLCPCB's standard size. J6 pads are 1.12 mm wide to keep the ring round its holes.
- **Stackup:** JLC04161H-7628 is now in the board file. `Scotch.kicad_dru` has the receiver's hole clearances: 0.2 mm from unplated holes, 0.3 mm from plated part holes.
- Nothing else moved. DRC: 0 errors, 0 unconnected. ERC: 0 errors. The board matches the schematic apart from the four mounting holes.

## Enclosure notes for the e-paper (2026-12-21)
**Decided (Cal, 2026-12-21): keep the e-paper. The transmitter housing must have a protective window over the screen.** Alternatives looked at: Sharp memory LCD, 2.42" SSD1309 OLED as on the LineScale 3 (which sits behind a 1.5-2 mm polycarbonate window).
The transmitter is used outdoors. Good Display rates the GDEM0154D67WT -25 to +50 C operating, -25 to +70 C storage (spec p9, reliability tests p28), but warns that high temperature, humidity, sunlight or fluorescent light degrade the **unprotected** panel (p36).
- UV-blocking window in front of the panel (polycarbonate or UV-filter acrylic, or UV-cut film inside). Clear PETG/PLA passes UV.
- Do not coat the panel. (A sealed window and a desiccant pack were planned here; waterproofing was dropped on 2026-12-23.)
- Light-coloured shell or a sliding/flip cover over the screen, so it stays under 50 C in full sun.
- Cold: refresh slows below about 0 C; the SSD1681 internal temperature sensor picks the waveform.

## Layout reminders
- TPS63802: tight VIN cap/inductor/VOUT cap loop; AGND+FB divider joined to power GND at one point near the IC.
- No traces under the E22; solid ground there.
- ESD parts at the USB connector; USB pair short and side by side over ground.
- E-paper FPC: contact side and pin order confirmed from the makers' documents 2026-12-23, see the last section.

## Layout, first pass (2026-12-21)
Placed from scratch, autorouted with Freerouting 1.9, then checked with KiCad 10.0.9 DRC: **0 errors, 0 unconnected**. Warnings left: footprint-vs-library mismatches (stock footprints) and 2 silk-to-edge (J2/J5 bodies overhang the edge on purpose). Renders: `docs/layout/`. Scripts that rebuild it: `hardware/tools/layout/` (placement is in `pos.py`).
- **Board:** 52 x 84 mm, 1.6 mm, 4 layers: F.Cu signal + GND pour, In1 solid GND, In2 3V3 plane, B.Cu signal + GND pour (JLC04161H-7628 stackup). Rounded corners r 2 mm. All parts on top (one-sided assembly).
- **Rules (JLCPCB 4-layer, with margin):** 0.15 mm clearance / 0.2 mm track default, Power class 0.4 mm (VBUS, V_SYS, V_BATT, BATT_IN, +3V3, 3V3_RF, buck-boost switch nodes), Mid 0.3 mm (3V3_EPD, boost switch node, GND), USB 0.2 mm. Vias 0.6/0.3 (0.45/0.2 only at the TPS63802, J1 and ESP32 pad). Copper to edge 0.3 mm, 0.55 mm no-track strip round the edge.
- **Holes to copper (fixed 2026-12-22):** the first pass lowered the hole clearance rule from 0.25 to 0.15 mm, so planes and pours came within 0.15 mm of the M3 holes and USB-C pegs. JLCPCB asks for 0.2 mm (NPTH to track, jlcpcb.com capabilities page). `Scotch.kicad_dru` now holds every pour 0.25 mm from holes. The project minimum is 0.19 mm, not 0.2, only because KiCad's stock USB-C footprint has four GND pads 0.194 mm from its pegs.
- **ESP32 antenna:** module flush with the top edge; the 48 x 21 mm keep-out from the footprint now covers all four copper layers, so the top 6 mm of the board has no copper at all (Espressif HW design guidelines).
- **E22:** no tracks or vias under the module on any layer; F.Cu GND pour and In1 GND under it, In2 3V3 plane cut out under it. IPEX is at the top-left corner of the module. C8/C9 + R32 at the 3V3_RF pin.
- **TPS63802 (TI SLVSEU9D layout guide):** C4 VIN, L1 and C5 VOUT within 2 mm of the pins, hand-routed. Quiet ground: R3 (FB bottom) runs to AGND pin 3, pin 3 to GND pin 2 and to the centre GND pin 8 with one via there; R3 pad 1 and pins 2/3 have no pour connection and a no-pour area keeps the top pour off that island, so switching current can't flow through the FB reference (Hayes Ch 9 p77).
- **Decoupling:** C2 100 nF + C3 22 uF at ESP32 pin 2, e-paper caps in a row above J1, every GND/3V3 pad has its own via into the planes (Hayes Ch 10 p85-87). 102 GND stitching vias tie the outer pours to In1.
- **USB (moved 2026-12-21, Cal chose to shorten the pair):** J2 is on the LEFT edge, centred at y 121.8, opening facing -X, right beside the ESP32 USB pins. U5 USBLC6 sits between J2 and R26/R27. Pair is now D+ 11.3 mm, D- 12.3 mm in total, all on F.Cu (measured 2026-12-22 after the review fixes; was 80-86 mm with J2 on the bottom edge), well under the FS USB critical length (Hayes eq 14.1 p116). VBUS now runs about 115 mm down the left side at 0.4 mm to the charger.
- **ESD:** BAV99 clamps D5/D6 + R16/R18 next to J3 (Hayes Fig 5.6 p33); R17/R19 + C13/C14 filters at the ESP32 pins.
- **Mounting holes (agreed with the housing thread, PR 13):** 4 x M3 (3.2 mm NPTH) with a 7.2 mm no-track/no-via circle on F.Cu and B.Cu for the bosses: H1 (104.0, 178.0), H2 (148.5, 145.5), H3 (104.0, 154.0), H4 (147.6, 180.1). They are PCB-only footprints (not in the schematic): leave "Delete footprints with no symbols" unticked when updating from the schematic. To make room, J5 moved to (139.6, 180.5), C26, TP8 and TP11 moved, and D5/D6/R16/R18 shifted 2 mm left.
- **Battery sense:** R12 (V_BATT side of the 1M/1M divider) sits by the battery path at (133.4, 177.1); R13 and C12 are at the ESP32 ADC pin (C12 2.7 mm from pin 39), so the long BATT_ADC trace is held low-impedance by C12 at the pin end.
- **Assumed mechanics (check with the enclosure):** e-paper glass sits about 4 mm over the middle of the board with the FPC tail folding back into J1 (opening faces the bottom edge); ARM/FIRE (J3), power switch (J6) and battery (J5) on cables.
- **Silkscreen labels (Cal asked 2026-12-21):** BATT + / -, PWR SW, ARM FIRE GND, USB, E-PAPER, LORA, RST, BOOT, CHG, RED/GRN LEDs, every test pad named (TX, RX, GND, VBUS, VSYS, VBAT, 3V3, PWREN, EN, BOOT), board name and version. J4 pin names (3V3 IO2 IO39-42 IO47 GND) are on the back silk. Text is 0.8-1.0 mm, nothing on pads, and nothing in the antenna strip. Small passive refs that would sit on pads stay hidden on silk (still on F.Fab).
- **Still to check by eye:** 3D models for the stock parts load on the Mac (not in the container).

## Layout check against Hayes and further reading (2026-12-21, Cal asked)
Checked by script (`hardware/tools/layout/hcheck.py`, `hcheck2.py`) and by eye. Fixed:
- **Traces over plane gaps (Ch 12 p100 item 2, Ch 13 Rule 1 p109):** the In2 3V3 plane had a cut-out under the E22, and 16 mm of EPD_RST plus 4-5 mm of SPI_SCK, LoRa_RST and RXEN ran over the gap on B.Cu. The cut-out isn't needed (In1 GND already sits between the module and In2), so it's gone. What's left is under 3 mm per net, where traces pass via antipads.
- **Crosstalk, 3-W rule (Ch 12 p100 item 4):** SPI_SCK ran 22 mm alongside SPI_MOSI closer than 3W. That coupling is gone after the re-route. Forcing 3W with a netclass failed because the 0.5 mm FPC and 1.27 mm ESP32 pitches can't meet it.
- **Decoupling placement (Ch 10 p86-87, TI SLYP173):** C6 (charger output) moved from 9.0 mm to 2.2 mm from MCP73831 pin 3; C16 (e-paper VCI) from 9.1 to 3.2 mm (the cap row now follows the J1 pin order); C12 from 8.0 to 2.7 mm from the ADC pin.
- **ESD at the connector (Ch 5 Fig 5.6 p33, TI SLYA014):** USBLC6 now 4.5 mm from J2 (was 5.7). BAV99 clamps D5/D6 now 5.8/6.2 mm from J3 (were 6.6-8.0), with R16/R18 beside them.
Accepted, with reasons:
- **Layer changes on fast nets (Ch 13 §11 p111):** SPI and USB_D+ change layers 2-3 times. B.Cu references In2 (3V3), so the return current crosses through decoupling caps rather than a return via. That's fine at SPI's 10 MHz with 33R source termination (Ch 16 p139) and at 12 Mbps full-speed USB.
- **ARM_SW / EPD_CS run 8 mm together:** ARM_SW is filtered by R17 1k + C13 10 nF (10 us) before the MCU, so ns-long crosstalk pulses can't trip it.
- **LoRa_RXEN / SPI_MOSI run 20 mm together on B.Cu, closer than 3W** (Ch 12 p100): RXEN is a driven level that only changes between transmit and receive, so short pulses from MOSI should not matter. Not measured.
- **C13/C14 sit 9 mm from the ESP32 pins** because the left strip is full. They still filter; moving them is a nice-to-have.
- **Stackup:** 4-layer sig/GND/3V3/sig matches Hayes Table 13.2 p109 (each signal layer next to a plane). The 3V3/GND pair is about 1 mm apart, so it gives no useful interplane decoupling (corrected 2026-12-22): the capacitors do that job.

## Review fixes (2026-12-22, Cal asked)
From the full schematic and PCB review. KiCad 10 DRC after the changes: 0 errors, 0 unconnected; the PCB matches the schematic apart from the four mounting holes. Where this differs from the layout notes above, this section is current.
- **USB unplug (both boards):** R8 100k -> 10k and C25 10 nF -> 220 nF. Before, pulling USB with the cell below about 3.6 V could reset the board: Q1 took about 90 ms to turn on while V_SYS ran through its body diode, under the 3.0 V cutoff. This comes from a simulation. **Bench check:** run from a cell at about 3.5 V, unplug USB, and confirm the board does not restart.
- **LEDs (both boards):** R14/R15 680R -> 150R (8-9 mA) and D4 -> APT1608CGCK. Check the brightness behind the light pipe in sunlight.
- **USB pair:** D+ and D- now run side by side on the top layer from J2 straight through U5 to R26/R27, with no vias (9.5 and 10.4 mm, plus under 2 mm to the ESP32). U5 is turned so the pair flows through it, and R2/R5 sit either side. VBUS joins its two J2 pads and U5 on the bottom layer (Hayes Ch 17 p149).
- **E-paper boost:** moved from the right of J1 to its left end, beside pins 2 and 3. EPD_RESE went from 36 to 4 mm, EPD_GDR from 35 to 5 mm, C23 to L2 from 14.5 to 0.9 mm. C22 and C20 are now 2.3 and 3.5 mm from J1 pins 21 and 23 (were about 18). J1, the USB connector, the mounting holes and the board outline have not moved. (Hayes Ch 9 p77, Ch 10 p86.)
- **Trade-offs:** SPI_SCK now has 4 vias instead of 2, and C16-C19 are up to 0.8 mm (C21 2.4 mm) further from J1.
- **Receiver only:** R36 10k bleeds the solenoid capacitor after disarm (see `hardware/Receiver/README.md`).

## D2 moved clear of the e-paper ribbon (2026-12-22)
D2 (STPS1H100A, SMA, up to 2.65 mm tall) sat 1.3 mm in front of J1's opening, in the path of the screen's ribbon. Found in the housing inspection. Where this differs from the notes above, this section is current.
- **Move:** D2 went from (127.5, 166.5) to (127.6, 177.1), turned 180 degrees, so its anode sits over the existing VBUS track beside the charger. V_SYS has a new 0.4 mm track to its cathode, V_BATT shifted 0.25 mm beside it, and three GND stitching vias moved. The schematic, parts list, connectors, holes and outline are unchanged.
- **Track lengths:** VBUS 110 to 106 mm, V_SYS 40 to 46 mm, V_BATT unchanged at 61 mm.
- **Keep clear:** no tall parts in front of J1, x 119 to 133, y 163.6 to 171. Only R23 (0603) and the edge of Q1 (SOT-23, about 1.1 mm) are in or next to it now.
- **Checks:** KiCad 10 DRC 0 errors, 0 unconnected; the PCB matches the schematic apart from the four mounting holes. The panel and `jlcpcb/` files were remade. D2 is the only line that changed in `cpl.csv` and `bom.csv` did not change. **Do not order from files made before this change.**
- **Silkscreen:** R12's reference is hidden and D2's is below the part, for room.

## E-paper interface and connector check (2026-12-23)
Cal asked for the maker's recommended interface and connector. Checked against Good Display's panel spec, its DESPI-C02 adapter board (spec V2.0 and schematic), its usage guidelines, and Jushuo's connector drawing, all in [`reference/`](reference/README.md). **No board change is needed.**
- **Interface:** the panel takes 4-wire or 3-wire SPI, set by BS1 (spec 6.4.1). BS1 low is 4-wire, as on this board and in Good Display's circuit.
- **Pins:** all 24 match the spec's pin table and circuit (sections 5 and 9). Pins 1, 4, 6, 7 and 19 are open, as in that circuit.
- **Boost parts:** Si1308EDL, three MBR0530, 47 uH, 2.2R sense and 1M pull-down are the spec's values. The adapter board also asks for 2.2R with Solomon (SSD) driver chips, and this panel's is an SSD1681. C20 and C22 are 50 V where the spec asks for at least 25 V.
- **Contact side:** Good Display recommends a 24-pin 0.5 mm connector with **top** (or top and bottom) contacts. That is for a ribbon plugged in flat with the screen facing up, because the contacts are on the screen's front. Here the ribbon folds back under the screen, so its contacts face the board, and J1 is a **bottom**-contact part (the F in AFC07-S24**F**CA means lower). A top-contact part such as AFC07-S24**E**CA would not work.
- **Pin 1:** on the left seen from the front of the screen, still on the left after the fold, and on the left at J1.
- **Ribbon:** 0.30 mm thick, 12.5 mm wide, 6.2 mm stiffener. Jushuo asks for 0.30, 12.5 and at least 6.0 mm.
- **Fold (estimate from the drawings, not measured):** with the glass where the case holds it, the loop has a radius of about 1.7 mm (Good Display asks for over 0.5) and reaches about 3.6 mm past the glass, to y 169. Good Display shows 1.0 to 1.5 mm for a ribbon glued to the back of its own glass, which a screen 3.6 mm above the board can't do.
- **Handling:** fold the ribbon backward, once only, and never toward the front. Slide J1's latch open first, and never plug or unplug it with the power on.
- **Firmware:** Good Display recommends at least 180 s between updates, a full refresh after every 5 partial ones, and deep sleep in between.

## Remaining review findings fixed, board v0.2 (2026-12-23)
Cal asked for the rest of the review's findings to be fixed, including the optional ones. Where this differs from the notes above, this section is current. Connectors, mounting holes and the outer 52 x 84 mm size have not moved.
- **Charge current (finding 6):** R7 2.2k to 3.3k, 455 to 303 mA (MCP73831 datasheet, 1000 V / R). Same as the receivers.
- **Battery cutoff (7):** R24 1M to 200k and R23 510k to 100k. The TPS63802's EN pin can leak up to 0.2 uA, which moved the old cutoff by up to 0.2 V and now moves it by 0.04 V. Cutoff 3.01 V, restart 3.31 V. C25 went from 220 nF to 1 uF so EN keeps the same hold-up (67 ms) through a USB unplug. The divider takes about 14 uA while the switch is on, nothing when off.
- **Battery and USB power tracks (8):** 0.4 mm to 0.72-0.8 mm on the battery path (J5, Q3, Q1, U3) and the main VBUS run down the left edge to D2 and the charger. Shorter necks remain at pads and between U5 and J2 (0.5-0.6 mm), and 0.4 mm where only a test pad, Q1's gate or the 0.3 A charge current is fed. BATT_IN now runs straight down from Q3, and C26 is fed from the VBAT test pad side.
- **3.3 V output (9):** three more vias at C5, so five carry the output to the 3V3 plane.
- **ESP32 antenna (10):** the board is cut away under and beside the antenna: a notch from x 113 to 139.5, 6 mm deep, 1 mm inside corners. Espressif asks for this when the antenna can't hang past the board edge. The last 6 mm of the module now sits over air: don't press on it.
- **MODE (11):** R37 (0R, fitted) ties MODE to GND as before. R38 (not fitted) would tie it to 3V3 for forced PWM. Fit one, never both.
- **E-paper boost (15):** C27, 1 uF 50 V 0603, sits beside D7. D7 moved 1.15 mm left, R32 0.2 mm and R20 0.15 mm right to make room.
- **Also:** TP8 (PWREN) moved to (130.6, 169.4), and three GND vias moved. `panel.py` can now cut a panel whose top edge has a notch; the tabs did not move.
- **Checks:** KiCad 10 DRC 0 errors, 0 unconnected; the PCB matches the schematic apart from the four mounting holes. Order files remade: all 168 parts land within 0.3 mm of their pads in JLCPCB's own drawings (no drawing exists for L2), and the panel's copper matches the board's apart from the trim at the break holes.
- **Not a board change:** the firmware pins (13) and keeping screen refreshes out of radio traffic (14) are done in the `transmitter_board` build. The packet-loss comparison is still a bench test.
