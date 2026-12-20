# Reference documents

Datasheets for the parts on the Scotch custom board, plus the course notes the design cites. The master copy also lives in the project files; add new datasheets to both.

| File | Covers | Used for |
|---|---|---|
| `ENCE461_High_Speed_Digital_Design_Hayes.pdf` | Dr Michael P. Hayes, ENCE461 *High-Speed Digital Design* v62 | Decoupling, ESD, LED drive, layout rules cited as "Hayes Ch n, p" |
| `ESP32-S3-WROOM-1_WROOM-1U_datasheet.pdf` | ESP32-S3-WROOM-1 (Espressif, v1.8) | MCU module, pin map (Table 3-1) |
| `E22-900M22S_Ebyte_user_manual.pdf` | Ebyte E22-900M22S | LoRa module pinout, SPI limit, layout keep-out |
| `TPS63802_TI_buck-boost_datasheet.pdf` | TI TPS63802 (SLVSEU9D) | 3V3 buck-boost, Fig 10-1 values, layout |
| `MCP73831_Microchip_LiPo_charger_datasheet.pdf` | Microchip MCP73831 (DS20001984H) | LiPo charger, PROG resistor, STAT |
| `GDEM0154D67WT_GoodDisplay_spec.pdf` | Good Display GDEM0154D67WT 1.54" e-paper | Transmitter display, FPC pinout, boost circuit (Sec 9) |
| `SSD1681_Solomon_driver_IC.pdf` | Solomon Systech SSD1681 | E-paper driver command set (firmware) |
| `TLV775_TI_LDO_datasheet.pdf` | TI TLV775 LDO | Compared against the TPS63802; not on the board |

## Still to add

These parts are in the schematic or planned for it, but their datasheets are not here yet:

| Part | Maker | Role |
|---|---|---|
| USBLC6-2SC6 | ST | USB ESD protection |
| USB4105-GF-A | GCT | USB-C receptacle |
| DMG2305UX-7 | Diodes Inc | Power-path P-FET (gate rating and pinout to confirm) |
| B5819W or SS14 | various | VBUS Schottky |
| SX1262 | Semtech | Radio chip inside the E22 (register and IRQ details) |
| Si1308EDL | Vishay | E-paper boost MOSFET (pinout to confirm) |
| MBR0530 | onsemi | E-paper boost Schottky diodes |
| DFE201612E-R47M | Murata | TPS63802 inductor |
| EVQPNF05M | Panasonic | RESET and BOOT buttons |
| Red and green 0603 LEDs | not chosen | Indicators |
