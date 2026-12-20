# Scotch PCB: status

KiCad 10 project for the custom board (ESP32-S3-WROOM-1 + Ebyte E22-900M22S).
During development the units are called **receiver** (on the highline, fires the
solenoid) and **transmitter** (the remote: ARM/FIRE + e-paper).

Project libraries: `lib/Scotch.kicad_sym`, `lib/Scotch.pretty` (via `${KIPRJMOD}`).
Datasheets are kept locally in `reference/` (not committed).
Design notes, part choices and the full pin map: [`README.md`](README.md).

## Done in the schematic (2026-12-20)
- ESP32-S3-WROOM-1: 3V3 with 22 uF + 100 nF, EN RC 10k/1 uF + RESET button, BOOT button on IO0 (10k pull-up).
- E22-900M22S on SPI (NSS IO8 with 10k pull-up, SCK IO9, MOSI IO10, MISO IO11, RST IO12, BUSY IO13, DIO1 IO14, RXEN IO7); DIO2 tied to TXEN; ANT unrouted (IPX antenna); 22 uF + 100 nF on VCC.
- USB-C (16P USB2.0): CC1/CC2 each 5.1k to GND, D+/D- pairs joined (USB_D+/USB_D- to IO20/IO19), SBU no-connect.
- TPS63802 buck-boost 3V3 from V_SYS (TI SLVSEU9D Fig 10-1: 0.47 uH DFE201612E-R47M, 10 uF in, 22 uF out, 511k/91k FB, MODE low, PG NC).
- MCP73831 charger: VBUS in, V_BATT out, 4.7 uF each side, PROG 2.2k (~450 mA), charge LED VBUS-470R-LED-STAT.
- Load-sharing power path (`docs/power_path.png`): VBUS -> Schottky -> V_SYS; DMG2305UX P-FET (S=V_SYS, D=V_BATT, G=VBUS, 100k to GND). Board runs from USB with no battery.

## Still to add
- USBLC6-2SC6 ESD on USB_D+/USB_D-/VBUS.
- BATT_ADC on IO1: 1M/1M divider from V_BATT + 100 nF.
- Green LED IO21, red LED IO38 (~2 mA, Hayes eq 6.2).
- Receiver: solenoid low-side driver on IO6 (+ flyback, bulk), latch switch IO5 (1k series + clamp, Hayes Fig 5.6).
- Transmitter: ARM IO4, FIRE IO6 (protected as above), e-paper GDEM0154D67WT on CS IO15 (10k pull-up), DC IO16, RST IO17, BUSY IO18 + Good Display boost circuit.
- Decide: one schematic with both variants or two boards (IO6 differs).
- Optional: test pads on TXD0/RXD0. Pick D2 part (B5819W/SS14, 1 A). Verify DMG2305UX datasheet.
- Run ERC, then layout (see layout reminders below).

## Layout reminders
- TPS63802: tight VIN cap/inductor/VOUT cap loop; AGND+FB divider joined to power GND at one point near the IC.
- No traces under the E22; solid ground there.
- ESD parts at the USB connector; USB pair short and side by side over ground.
- E-paper FPC: check connector contact side vs panel tail.
