# Heltec prototype

> **Not in the current build.** The firmware was first written for these development boards, and the first bench tests of arming, firing and passing messages along still use them. The current build has its own [transmitter](../../hardware/Scotch/README.md) and [receiver](../../hardware/ReceiverServo/README.md) boards, which share the radio and arm/fire code.

## Hardware

Every unit, transmitter and receiver, is the same Heltec WiFi LoRa 32 V4.3.1. The receiver adds a release driver on GPIO6: a MOSFET into a test LED for the bench. The release itself will be driven by the custom board.

```mermaid
flowchart LR
    BAT["1S LiPo<br/>1500 mAh receiver<br/>1000 mAh+ transmitter"] --> PWR["Board power"]
    BAT -. "divider, ADC_Ctrl GPIO37<br/>read on GPIO1" .-> MCU

    subgraph HELTEC["Heltec WiFi LoRa 32 V4.3.1"]
        MCU["ESP32-S3R2<br/>16 MB flash, 2 MB PSRAM"]
        RADIO["SX1262 LoRa radio<br/>TCXO 1.8 V on DIO3"]
        FEM["KCT8103L front end<br/>PA + LNA"]
        OLED["0.96 in OLED<br/>SSD1315, I2C"]
        UI["PRG button GPIO0, LED GPIO35<br/>Transmitter: ARM switch GPIO4, FIRE button GPIO6<br/>Receiver: release output GPIO6"]
        MCU -- "SPI: NSS 8, SCK 9, MOSI 10, MISO 11<br/>RST 12, BUSY 13, DIO1 14 IRQ" --> RADIO
        RADIO -- "RF + DIO2 to CPS (TX/RX switch)" --> FEM
        MCU -- "VFEM_Ctrl 7, CSD 2, CTX 5" --> FEM
        MCU -- "SDA 17, SCL 18, RST 21<br/>power via Vext GPIO36" --> OLED
        MCU --- UI
    end

    PWR --> HELTEC
    FEM --> ANT(("Antenna<br/>~2 dBi, max 28 dBm out"))
    MCU -- "release GPIO6<br/>pull-down on gate" --> DRV["MOSFET driver<br/>(receiver only)"]
    DRV --> ACT["Test LED on the bench"]
```

Receivers listen with the front-end LNA bypassed (about 5.8 mA instead of about 13 mA), which uses about 975 mAh a week. The 1500 mAh cell that fits the receiver box gives about 1.5 weeks against the 1 week target; light sleep between packets should stretch that. Battery voltage goes back to the transmitter in every STATUS and FIRED reply, with a low-battery flag below 3.5 V.

## Builds

| Build | What it is |
|---|---|
| `bringup` | Board check and link test. Same build on every board |
| `remote` | The transmitter |
| `receiver` | A receiver. Its release output is a 200 ms pulse |

```sh
pio run -e bringup -t upload      # board check
pio run -e remote -t upload       # transmitter
pio run -e receiver -t upload     # receiver
```

They need `include/secrets.h`, except `bringup`, see [Setting up a kit](../../README.md#setting-up-a-kit). If upload can't find the board, hold PRG, tap RST, release PRG, then upload again. PRG on the transmitter also picks the target. With more than 5 receivers its screen shows the 4 that most need attention and a count of the rest.

## Wiring

Transmitter ARM toggle between GPIO4 and GND, FIRE push button between GPIO6 and GND. Receiver release output GPIO6 drives the MOSFET gate, with a pull-down resistor (10 kOhm to GND) so it stays off during reset. For the bench the MOSFET drives an LED and resistor.

## Bring-up checklist (per board)

1. Flash `bringup`, open the monitor. LED blinks 3 times, OLED shows ID, battery and radio state.
2. `i` prints the board info. Front end should read `KCT8103L (V4.3)`.
3. `b` battery reading: compare with a multimeter on the battery plug and adjust `VBAT_DIVIDER` in `lib/board/src/pins.h` if it is off by more than ~50 mV.
4. With two boards powered, press PRG (or type `p`) on one. The other answers; both screens show RSSI/SNR each way.
5. `l` toggles the receive path between LNA and bypass. On the bench the RSSI should change by roughly 20 dB.

Bench output defaults to about 0 dBm at the antenna. `w <dBm>` changes it; the code caps it at 28 dBm (LIPD limit with the stock ~2 dBi antenna). Always have antennas fitted before transmitting.

## Pin notes (V4.3.1)

From Heltec's pinout and Meshtastic's `heltec_v4` variant:

- Front end KCT8103L: VFEM_Ctrl GPIO7 (rail), CSD GPIO2 (enable), CTX GPIO5 (receive: LOW = LNA, HIGH = bypass; must be HIGH to transmit). CPS is driven by SX1262 DIO2, so RadioLib's `setDio2AsRfSwitch(true)` handles TX/RX switching.
- SX1262: NSS 8, SCK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14, TCXO 1.8 V on DIO3.
- OLED: SDA 17, SCL 18, RST 21, powered by Vext (GPIO36, LOW = on).
- Battery: ADC_Ctrl GPIO37 HIGH, read GPIO1.
- LED GPIO35, PRG button GPIO0.
- Project I/O: GPIO4 (transmitter ARM switch) and GPIO6 (transmitter FIRE button, receiver release output). Both are plain ADC1 pins on the header, not strapping pins.

The custom boards keep the SX1262 pins, BATT on IO1 and GPIO6 (FIRE button on the transmitter, servo pulses on the receiver). GPIO4 is still ARM on the transmitter, but on the receiver board it switches on the servo supply. See the [custom board pin map](../../README.md#custom-board-pin-map).
