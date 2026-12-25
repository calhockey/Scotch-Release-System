# Reference documents

Datasheets for the parts on both custom boards (transmitter here, receiver in `../../ReceiverServo`), plus the course notes the design cites. The master copy also lives in the project files; add new datasheets to both.

| File | Covers | Used for |
|---|---|---|
| `ENCE461_High_Speed_Digital_Design_Hayes.pdf` | Dr Michael P. Hayes, ENCE461 *High-Speed Digital Design* v62 | Decoupling, ESD, LED drive, layout rules cited as "Hayes Ch n, p" |
| `hayes-further-reading.md` | Every further-reading entry and link in the Hayes notes, by chapter | Live/moved status of each link (checked 2026-12-20) |
| `ESP32-S3-WROOM-1_WROOM-1U_datasheet.pdf` | ESP32-S3-WROOM-1 (Espressif, v1.8) | MCU module, pin map (Table 3-1) |
| `E22-900M22S_Ebyte_user_manual.pdf` | Ebyte E22-900M22S | LoRa module pinout, SPI limit, layout keep-out |
| `TPS63802_TI_buck-boost_datasheet.pdf` | TI TPS63802 (SLVSEU9D) | 3V3 buck-boost, Fig 10-1 values, layout |
| `MCP73831_Microchip_LiPo_charger_datasheet.pdf` | Microchip MCP73831 (DS20001984H) | LiPo charger, PROG resistor, STAT |
| `GDEM0154D67WT_GoodDisplay_spec.pdf` | Good Display GDEM0154D67WT 1.54" e-paper | Transmitter display, FPC pinout, boost circuit (Sec 9) |
| `DESPI-C02_GoodDisplay_adapter_board_spec.pdf` | Good Display DESPI-C02 adapter board (V2.0, 2025-10-26) | Maker's advice on the connector's contact side, sense resistor, inductor and MOSFET |
| `DESPI-C02_GoodDisplay_adapter_board_schematic.pdf` | Good Display DESPI-C02 schematic (V1.0) | Maker's own e-paper driver circuit |
| `GoodDisplay_ePaper_usage_guidelines.pdf` | Good Display e-paper usage guidelines | Ribbon folding, update intervals, handling |
| `SSD1681_Solomon_driver_IC.pdf` | Solomon Systech SSD1681 | E-paper driver command set (firmware) |
| `USBLC6-2_ST_USB_ESD_datasheet.pdf` | ST USBLC6-2SC6 | USB ESD protection at the connector |
| `USB4105_GCT_USB-C_receptacle_drawing.pdf` | GCT USB4105-GF-A and -120 (longer shell stakes, same pads) | USB-C receptacle footprint and drawing |
| `STPS1H100_ST_Schottky_datasheet.pdf` | ST STPS1H100A (1 A, 100 V, SMA) | D2, VBUS to V_SYS power-path Schottky. IR max 4 uA at 100 V, 25 C |
| `Si1308EDL_Vishay_N-FET_datasheet.pdf` | Vishay Si1308EDL (SC-70) | E-paper boost MOSFET. Rated 30 V V_DS, ±12 V V_GS |
| `MBR0530_onsemi_Schottky_datasheet.pdf` | onsemi MBR0530 | Transmitter: e-paper boost Schottky diodes |
| `TPS61023_TI_boost_datasheet.pdf` | TI TPS61023 (SLVSF14B) | Receiver: U6, 5 V servo boost. Fig 10-1 layout, 0.595 V reference |
| `TPS2553_TI_current-limit_switch_datasheet.pdf` | TI TPS2553 (SLVS841G) | Receiver: U7, servo power switch. Current limit from eq 2 |
| `SN74AHCT1G125_TI_buffer_datasheet.pdf` | TI SN74AHCT1G125 (SCLS378P) | Receiver: U8, 3.3 V to 5 V servo signal |
| `DRV5055_TI_linear_Hall_sensor_datasheet.pdf` | TI DRV5055A1 (SBAS640C) | Receiver: U9, pin sensor. 60 mV/mT at 3.3 V |
| `FNR-S_Changjiang_inductor_series_datasheet.pdf` | Changjiang FNR-S series, FNR4030S1R0 | Receiver: L2, 1 uH. 5.26 A minimum saturation (p9) |
| `SER0039_DFRobot_9g_servo_datasheet.pdf` | DFRobot SER0039, an MG90S-size servo | Release servo, for size and speed. It gives 0.3 A stalled; an MG90S was [measured at 0.7 A](https://protosupplies.com/product/servo-motor-micro-mg90s/), which the board is sized for |
| `TI.08.C.0111_Taoglas_antenna_datasheet.pdf` | Taoglas TI.08.C.0111, 54 mm stub, SMA male | The antenna on both units |
| `KCD11-2P_Hanxia_rocker_switch_drawing.pdf` | Hanxia HX KCD11-2P (LCSC C6917319 family) | Power switch on both units: hole 9 x 14 mm, panel 0.6 to 1.5 mm. Rated 1 A at 250 V AC, so buy a 3 A one of the same size |
| `CAB.011_Taoglas_UFL-SMA_cable_datasheet.pdf` | Taoglas CAB.011 | U.FL to SMA bulkhead cable, both units |
| `SX1261-2_Semtech_radio_datasheet_rev1.1.pdf` | Semtech SX1262, rev 1.1 (2017) | Radio chip inside the E22: registers and IRQs. A newer revision exists at Semtech |
| `AO3401A_AOS_P-FET_datasheet.pdf` | Alpha & Omega AO3401A | Q1, Q3, both boards. 30 V, VGS 12 V max, 85 mOhm at 2.5 V |
| `1N4148WS_JSCJ_diode_datasheet.pdf` | JSCJ 1N4148WS (SOD-323) | Receiver D5: lets `PWR_HOLD` lift the regulator's enable pin but not hold it down |
| `BAV99_Nexperia_dual_diode_datasheet.pdf` | Nexperia BAV99 | Transmitter D5, D6 (ARM and FIRE) input clamps |
| `KT-0603R_Kento_red_LED_datasheet.pdf` | Kento KT-0603R | D1, D3, both boards |
| `APT1608CGCK_Kingbright_green_LED_datasheet.pdf` | Kingbright APT1608CGCK | D4, both boards |
| `ANR3015_APV_inductor_series_datasheet.pdf` | APV ANR series, ANR3015T100M and ANR3015T470M | Transmitter L2, 47 uH |
| `DFE201612E_Murata_inductor_datasheet.pdf` | Murata DFE201612E-R47M | L1, both boards |
| `PH_JST_connector_datasheet.pdf` | JST PH: B2B, B3B and B4B-PH-K-S | J3, J5 on every board. 2 A, 24 AWG max |
| `ZH_JST_connector_datasheet.pdf` | JST ZH: B2B-ZR | J6 |
| `AFC07-S24FCA-00_Jushuo_FPC_connector_drawing.pdf` | Jushuo AFC07-S24FCA-00 | Transmitter J1. The "F" means lower contacts |
| `EVQPN_Panasonic_button_datasheet.pdf` | Panasonic EVQPE1, EVQPN and EVQ5P | Transmitter SW1, SW2: EVQPE104K. Not fitted on the receiver |
| `UNI-ROYAL_chip_resistor_datasheet.pdf` | UNI-ROYAL thick film | All resistors |
| `CL_Samsung_capacitor_catalogue_2015.pdf` | Samsung CL series | Most ceramics on both boards, including transmitter C20, C22 (CL21B105KBFNNNE) and C23, C24 (CL21A475KAQNNNE) |
| `CC_X7R_Yageo_capacitor_datasheet.pdf` | Yageo CC X7R, CC0603KRX7R9BB104 | 100 nF, both boards: transmitter C2, C9, C11, C12; receiver C2, C11, C12 |
| `0603B103K500NT_Fenghua_capacitor_datasheet.pdf` | Fenghua 0603B103K500NT | 10 nF, both boards: transmitter C13, C14; receiver C13, C20 |

## Not used in the current build

Parts from earlier versions and options that were compared. Here "receiver" means the [solenoid receiver board](../../../docs/development-appendix/solenoid-receiver-board.md).

| File | Covers | Used for |
|---|---|---|
| `DMG2305UX_Diodes_P-FET_datasheet.pdf` | Diodes Inc DMG2305UX | Power-path P-FET until 2026-12-22, replaced by the AO3401A |
| `1N5819HW_Diodes_Schottky_datasheet.pdf` | Diodes Inc 1N5819HW (1 A, 40 V, SOD-123) | Former VBUS Schottky, replaced 2026-12-21 because of reverse leakage (10-50 uA at 4 V, 25 C) |
| `BAV99_onsemi_dual_diode_datasheet.pdf` | onsemi BAV99L (SOT-23) | Clamp diodes until 2026-12-22 (Hayes Fig 5.6). Pin 1 anode, 2 cathode, 3 common |
| `TPS61040_TI_boost_datasheet.pdf` | TI TPS61040 (SLVS413L) | Solenoid receiver: 20 V solenoid boost U7. Fig 7-1 values, eq 5 FB divider, Table 7-2/7-3 parts |
| `TPS22917_TI_load_switch_datasheet.pdf` | TI TPS22917 (SLVSDW8B) | Receiver: U6 soft-start switch in front of the boost. CT slew (eq 5-6), QOD |
| `DMN3404L_Diodes_N-FET_datasheet.pdf` | Diodes Inc DMN3404L (DS31787) | Receiver Q2 until 2026-12-22, replaced by the AO3400A |
| `TLV775_TI_LDO_datasheet.pdf` | TI TLV775 LDO | Compared against the TPS63802; not on the board |
| `TAU0730TM-14_Chaocheng_solenoid_datasheet.pdf` | Chaocheng TAU0730TM-14, sold as Adafruit 412 | Latch solenoid: 12 V, 40 Ohm, about 0.5 N at 4 mm, at least 5 N closed, -5 to 60 C |
| `TAU0730TM-14_Chaocheng_solenoid_drawing.pdf` | The same, dimension drawing | 29.7 x 17 x 14 mm frame, 51.9 mm overall, 4.9 mm stroke |
| `D2F_Omron_latch_switch_datasheet.pdf` | Omron D2F series, D2F-01L | Latch switch: gold contacts, minimum load 1 mA at 5 V |
| `TI.92.2113_Taoglas_antenna_datasheet.pdf` | Taoglas TI.92.2113, 198 mm whip | Not used since 2026-12-23. Fits the transmitter's SMA if more range is needed |
| `AO3400A_AOS_N-FET_datasheet.pdf` | Alpha & Omega AO3400A | Receiver Q2 solenoid switch. 30 V, 48 mOhm at 2.5 V |
| `B5819W_JSCJ_Schottky_datasheet.pdf` | JSCJ B5819W | Receiver D7 boost rectifier. 40 V, 1 A |
| `APT1608SURCK_Kingbright_red_LED_datasheet.pdf` | Kingbright APT1608SURCK | D1, D3 until 2026-12-22, replaced by the KT-0603R |
| `EEE-FT_Panasonic_electrolytic_datasheet_Chinese.pdf` | Panasonic FT series, EEE-FT1E102UP | Receiver C19. Text is Chinese; size G in the drawing on page 1 |
| `NR_Taiyo-Yuden_inductor_series_datasheet.pdf` | Taiyo Yuden NR series, NR3015T470M | Transmitter L2 until 2026-12-22, replaced by the ANR3015T470M |
| `GRM_Murata_capacitor_catalogue_C02E-19.pdf` | Murata GRM series (2014) | Transmitter ceramics until 2026-12-22 |
| `RC_L_Yageo_resistor_datasheet.pdf` | Yageo RC_L series | Receiver R19 |

## Still to add

| Part | Maker | Role | Why it is missing |
|---|---|---|---|
| 61300811121 | Würth | J4 header, not fitted on either board | Würth's site is blocked from the cloud: [datasheet](https://www.we-online.com/components/products/datasheet/61300811121.pdf) |

Pin orders checked: AO3401A and Si1308EDL are 1=G 2=S 3=D.
