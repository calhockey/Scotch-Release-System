# Reference documents

Datasheets for the parts on the Scotch custom boards (transmitter here, receiver in `../../Receiver`), plus the course notes the design cites. The master copy also lives in the project files; add new datasheets to both.

| File | Covers | Used for |
|---|---|---|
| `ENCE461_High_Speed_Digital_Design_Hayes.pdf` | Dr Michael P. Hayes, ENCE461 *High-Speed Digital Design* v62 | Decoupling, ESD, LED drive, layout rules cited as "Hayes Ch n, p" |
| `hayes-further-reading.md` | Every further-reading entry and link in the Hayes notes, by chapter | Live/moved status of each link (checked 2026-12-20) |
| `ESP32-S3-WROOM-1_WROOM-1U_datasheet.pdf` | ESP32-S3-WROOM-1 (Espressif, v1.8) | MCU module, pin map (Table 3-1) |
| `E22-900M22S_Ebyte_user_manual.pdf` | Ebyte E22-900M22S | LoRa module pinout, SPI limit, layout keep-out |
| `TPS63802_TI_buck-boost_datasheet.pdf` | TI TPS63802 (SLVSEU9D) | 3V3 buck-boost, Fig 10-1 values, layout |
| `MCP73831_Microchip_LiPo_charger_datasheet.pdf` | Microchip MCP73831 (DS20001984H) | LiPo charger, PROG resistor, STAT |
| `GDEM0154D67WT_GoodDisplay_spec.pdf` | Good Display GDEM0154D67WT 1.54" e-paper | Transmitter display, FPC pinout, boost circuit (Sec 9) |
| `SSD1681_Solomon_driver_IC.pdf` | Solomon Systech SSD1681 | E-paper driver command set (firmware) |
| `USBLC6-2_ST_USB_ESD_datasheet.pdf` | ST USBLC6-2SC6 | USB ESD protection at the connector |
| `USB4105_GCT_USB-C_receptacle_drawing.pdf` | GCT USB4105-GF-A | USB-C receptacle footprint and drawing |
| `DMG2305UX_Diodes_P-FET_datasheet.pdf` | Diodes Inc DMG2305UX | Power-path P-FET. Rated −20 V V_DS, ±8 V V_GS, so fine on a 1S cell and 5 V VBUS |
| `1N5819HW_Diodes_Schottky_datasheet.pdf` | Diodes Inc 1N5819HW (1 A, 40 V, SOD-123) | Former VBUS Schottky, replaced 2026-12-21 because of reverse leakage (10-50 uA at 4 V, 25 C) |
| `STPS1H100_ST_Schottky_datasheet.pdf` | ST STPS1H100A (1 A, 100 V, SMA) | D2, VBUS to V_SYS power-path Schottky. IR max 4 uA at 100 V, 25 C |
| `Si1308EDL_Vishay_N-FET_datasheet.pdf` | Vishay Si1308EDL (SC-70) | E-paper boost MOSFET. Rated 30 V V_DS, ±12 V V_GS |
| `MBR0530_onsemi_Schottky_datasheet.pdf` | onsemi MBR0530 | E-paper boost Schottky diodes; receiver boost rectifier D7 |
| `BAV99_onsemi_dual_diode_datasheet.pdf` | onsemi BAV99L (SOT-23) | ARM/FIRE input clamps, receiver latch input clamp (Hayes Fig 5.6). Pin 1 anode, 2 cathode, 3 common |
| `TPS61040_TI_boost_datasheet.pdf` | TI TPS61040 (SLVS413L) | Receiver: 20 V solenoid boost U7. Fig 7-1 values, eq 5 FB divider, Table 7-2/7-3 parts |
| `TPS22917_TI_load_switch_datasheet.pdf` | TI TPS22917 (SLVSDW8B) | Receiver: U6 soft-start switch in front of the boost. CT slew (eq 5-6), QOD |
| `DMN3404L_Diodes_N-FET_datasheet.pdf` | Diodes Inc DMN3404L (DS31787) | Receiver: Q2 solenoid switch. 30 V, 82 mOhm at VGS 3 V |
| `TLV775_TI_LDO_datasheet.pdf` | TI TLV775 LDO | Compared against the TPS63802; not on the board |

## Still to add

| Part | Maker | Role | Why it is missing |
|---|---|---|---|
| SX1262 | Semtech | Radio chip inside the E22 (register and IRQ details) | Semtech serves it through a page that needs a browser |
| DFE201612E-R47M | Murata | TPS63802 inductor | Murata's download goes through pim.murata.com |
| EVQPNF05M | Panasonic | RESET and BOOT buttons | industrial.panasonic.com did not answer |
| Red and green 0603 LEDs | not chosen yet | Indicators | |

Before layout, check the pin order of the DMG2305UX (SOT-23) footprint (Si1308EDL symbol checked 2026-12-21: 1=G 2=S 3=D) against the package drawings in their datasheets.
