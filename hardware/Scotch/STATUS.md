# Scotch PCB: status

KiCad 10 project for the custom board (ESP32-S3-WROOM-1 + Ebyte E22-900M22S).
During development the units are called **receiver** (on the highline, fires the
solenoid) and **transmitter** (the remote: ARM/FIRE + e-paper).

Project libraries: `lib/Scotch.kicad_sym`, `lib/Scotch.pretty` (via `${KIPRJMOD}`).
Datasheets are in `reference/`.
Design notes, part choices and the full pin map: [`README.md`](README.md).

## Board split (Cal, 2026-12-21)
Two separate projects. **This project is the transmitter.** The receiver will be a copy
of it, with the solenoid driver and latch input in place of the e-paper and ARM/FIRE.

## Done in the schematic (transmitter, 2026-12-21)
Sheet is now A3. ERC: 0 errors, 2 warnings (Q1 and Q2 "doesn't match library", see below).
- ESP32-S3-WROOM-1: 3V3 with 22 uF + 100 nF, EN RC 10k/1 uF + RESET button, BOOT button on IO0 (10k pull-up). Unused GPIOs have no-connect flags.
- E22-900M22S on SPI (NSS IO8 with 10k pull-up, SCK IO9, MOSI IO10, MISO IO11, RST IO12, BUSY IO13, DIO1 IO14, RXEN IO7); DIO2 tied to TXEN; ANT no-connect (IPX antenna). Pin types set from the Ebyte manual pin table.
- SPI nets renamed SPI_SCK / SPI_MOSI / SPI_MISO because the e-paper shares SCK and MOSI.
- USB-C (16P USB2.0): CC1/CC2 each 5.1k to GND, SBU no-connect, USBLC6-2SC6 (U5) on USB_D+/USB_D-/VBUS.
- TPS63802 buck-boost 3V3 from V_SYS; MCP73831 charger; load-sharing power path (unchanged).
- BATT_ADC on IO1: R12/R13 1M 1% divider from V_BATT, C12 100 nF.
- Status LEDs: IO38 -> 680R -> red APT1608SURCK, IO21 -> 680R -> green APT1608SGC, about 2 mA (Hayes Fig 6.16, eq 6.2 p45).
- ARM (IO4) / FIRE (IO6): J3 JST-PH 3-pin (ARM_SW, FIRE_SW, GND). Each input has a 10k pull-up, BAV99 clamp to the rails at the connector, 1k series and 10 nF at the pin (Hayes Ch 5 Fig 5.6, p33).
- E-paper J1 (GDEM0154D67WT, Jushuo AFC07-S24FCA-00 FPC): CS IO15 (R20 10k pull-up), DC IO16, RST IO17, BUSY IO18, BS1 to GND (4-wire SPI), VCI/VDDIO on 3V3. Caps C15-C21 1uF/25V per Good Display spec section 9.
- E-paper boost per Good Display spec section 9: L2 47 uH (NR3015), Q2 Si1308EDL, R21 1M gate pull-down, R22 2.2R sense, D7 to PREVGH (C22 1uF), C24 4.7uF pump with D8/D9 to PREVGL, C23 4.7uF input. Pinouts checked: Si1308EDL 1=G 2=S 3=D (Vishay p1), BAV99 1=A 2=K 3=common (onsemi), USBLC6 (ST).
- PWR_FLAGs on VBUS, V_SYS and GND.
- Spare GPIO header J4 (1x8 2.54 mm): 3V3, IO2, IO39, IO40, IO41, IO42, IO47, GND (nets SPARE_IOx). No ESD, internal use.

## Parts, footprints and 3D models (2026-12-21)
Every part now has a footprint, a datasheet link and Manufacturer/MPN fields. Resistors are Yageo RC0603FR-07 (0603, 1%). Caps are Murata GRM: 0603 for up to 4.7 uF/25 V on the charger, 0805 for 10 uF, 22 uF and the 4.7 uF/25 V e-paper boost caps (DC bias). D2 is 1N5819HW-7 (SOD-323, 1 A).
3D models: stock footprints use KiCad's own models. Scotch library footprints got models: E22 (EasyEDA STEP in lib/3d), SOT-23 for DMG2305UX, SOT-23-5 for TLV755. Stand-ins (check fit in the 3D viewer): EVQPNF05M uses SW_SPST_EVQPE1, DFE201612E uses DFE201610P, TPS63802 VSON-HR-10 uses WSON-10 2x3 mm, Jushuo AFC07 FPC uses Hirose FH12-24S (offset 0.25 mm), NR3015 uses APV ANR3015. KiCad has no models for those parts.
Datasheet links not fetched from here (proxy): Murata, Yageo, Kingbright, Taiyo Yuden, JST, Wurth, Panasonic.

## Still to do
- Q1 / Q2 library mismatch warnings: in Eeschema, Tools > Update Symbols from Library for Q1 and Q2 (the embedded copies differ from the installed library copies; pins are the same).
- Optional: test pads on TXD0/RXD0.
- Layout (see reminders below).
- Receiver project: copy this one, swap the e-paper/ARM/FIRE for the solenoid driver on IO6 (+ flyback, bulk) and latch switch on IO5.

## Layout reminders
- TPS63802: tight VIN cap/inductor/VOUT cap loop; AGND+FB divider joined to power GND at one point near the IC.
- No traces under the E22; solid ground there.
- ESD parts at the USB connector; USB pair short and side by side over ground.
- E-paper FPC: check connector contact side vs panel tail.
