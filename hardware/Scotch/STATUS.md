# Transmitter board: status

KiCad 10 project for the transmitter (the remote: ARM/FIRE + e-paper), built on an ESP32-S3-WROOM-1 and an Ebyte E22-900M22S. Design notes, part choices and the full pin map: [`README.md`](README.md). The receiver is its own project in [`../ReceiverServo`](../ReceiverServo/README.md).

## Where it stands (2026-12-25)
- Board v0.3: schematic, layout (52 x 84 mm, 4 layers), two reviews and JLCPCB order files are done. KiCad's checks give 0 errors and 0 unconnected.
- **Order from v0.3 only.** v0.2 had two faults, found in the [review against Hayes' further readings](../reviews/transmitter-further-readings-review-2026-12-25.pdf): on battery the ESP32's USB pull-up half switched off the battery transistor Q1, and the only ground of the 3.3 V regulator was a hole drilled through its own pad.
- Nothing has been ordered, built or measured.
- `Scotch.kicad_pcb` is the source of truth. Don't rerun the scripts in `hardware/tools/layout` over it.

## Still to do
- **First checks on a board, in this order:** battery only, switched on, USB out: TP4 (VBUS) to GND should read about 1 V or less (v0.2 would read about 2.3 V), and TP5 (V_SYS) should be within 0.1 V of TP6 (V_BATT). USB in, switch off: TP7 (3V3) should be under 1 V. Switch on: TP8 (PWREN) divided by TP5 should be 0.33; lower means resistance in the power switch. Then, in the case with the real switch wires, transmit continuously with ARM and FIRE released: the voltage across C13 and across C14 should stay above 3.0 V.
- **After that, on the bench:** fit the first e-paper screen (fold its ribbon once only, see [below](#e-paper-interface-and-connector-check-2026-12-23)); unplug USB with the cell at about 3.5 V and check the board doesn't reset; measure the battery cutoff (3.01 V off, 3.31 V on planned); check the LEDs in sunlight; compare packet loss with and without a screen refresh.
- **Firmware:** the `transmitter_board` build is written but has never run on a board, see [`README.md`](README.md#firmware-notes-for-the-new-board).
- In KiCad, "Update PCB from Schematic" must have "Delete footprints with no symbols" unticked, or the four mounting holes go.

## Keep these when changing the layout
- TPS63802: tight input capacitor, inductor and output capacitor loop. The quiet ground (AGND and R3) joins power ground at one point near the chip. The top ground runs unbroken from C4 through pin 8 to C5; no via in any of its pads.
- C28 and C29 (100 pF) and C30 and C31 (100 nF) stay beside the clamp diodes D5 and D6, not at J3.
- No tracks or vias under the E22 on any layer, with solid ground there.
- The USB pair stays short and side by side over ground, with U5 at the connector.
- The notch under the ESP32 antenna (x 113 to 139.5, 6 mm deep) stays free of board and copper.
- Nothing tall in front of J1, where the screen's ribbon runs: x 119 to 133, y 163.6 to 171.
- Fit R37 or R38, never both.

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

How the board got here, change by change, is in the [change log](../../docs/development-appendix/transmitter-board-log.md).
