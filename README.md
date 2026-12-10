# Scotch-Release-System (SCOTCH)

SCOTCH: firmware for the curtain rod highline remote release proof of concept, on Heltec WiFi LoRa 32 V4.3.1 boards (one remote, two or more receivers).

The receivers are **Scotch** units and the remote is the **Porterhouse**, because the scotch always beats the porterhouse. Design: `2026-12-09-comms-poc-design.md` in the project files.

## Toolchain

PlatformIO (VS Code extension or `pip install platformio`), Arduino framework, RadioLib for the SX1262, U8g2 for the OLED.

```sh
pio run -e bringup -t upload      # build and flash the bring-up firmware
pio device monitor                # serial console, 115200 baud
pio test -e native                # unit tests on the laptop
```

If upload can't find the board, hold PRG, tap RST, release PRG to enter the bootloader, then upload again.

## Environments

| Env | What it is |
|---|---|
| `bringup` | Board check and link test. Same build on every board. |
| `remote` | Porterhouse, the handheld remote (not written yet) |
| `receiver` | Scotch, the release receiver on the curtain rod (not written yet) |
| `native` | Unit tests on the laptop |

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

## Next

- `lib/proto`: packet format, HMAC tag, replay protection, with native tests.
- `lib/link`: send with retries and slot-timed replies.
- Remote and receiver state machines.
- Pick the receiver's release output GPIO (needs a pull-down on the MOSFET gate).
