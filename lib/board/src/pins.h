#pragma once
// Heltec WiFi LoRa 32 V4.3.1 (ESP32-S3R2 + SX1262 + KCT8103L front end).
// Sources: Heltec V4 pinout, cross-checked against Meshtastic's heltec_v4 variant
// (variants/esp32s3/heltec_v4/variant.h and src/mesh/LoRaFEMInterface.cpp).

namespace pins {

// SX1262
constexpr int LORA_NSS = 8;
constexpr int LORA_SCK = 9;
constexpr int LORA_MOSI = 10;
constexpr int LORA_MISO = 11;
constexpr int LORA_RST = 12;
constexpr int LORA_BUSY = 13;
constexpr int LORA_DIO1 = 14;
constexpr float LORA_TCXO_V = 1.8f;  // TCXO powered from SX1262 DIO3

// KCT8103L front end (V4.3). CPS is wired to SX1262 DIO2, so the radio switches
// TX/RX itself (RadioLib setDio2AsRfSwitch). The ESP32 controls:
constexpr int FEM_POWER = 7;  // VFEM_Ctrl: LDO for the front end, HIGH = on
constexpr int FEM_CSD = 2;    // chip enable, HIGH = on. Also a strap: reads HIGH on V4.3 (KCT8103L), LOW on V4.2 (GC1109)
constexpr int FEM_CTX = 5;    // RX: LOW = through LNA, HIGH = LNA bypassed. Must be HIGH while transmitting.

// Power and peripherals
constexpr int VEXT_CTRL = 36;  // LOW = Vext on (OLED power)
constexpr int ADC_CTRL = 37;   // HIGH = battery divider connected
constexpr int VBAT_ADC = 1;
constexpr float VBAT_DIVIDER = 4.9f * 1.045f;  // Meshtastic's calibrated multiplier; check against a multimeter
constexpr int LED = 35;
constexpr int BUTTON_PRG = 0;  // active LOW

// Project I/O on the header. GPIO4 and GPIO6 are plain ADC1 pins: not
// strapping pins and not used by anything on the board.
constexpr int RELEASE_OUT = 6;  // Scotch: MOSFET gate, HIGH = release. Needs a pull-down on the gate.
constexpr int ARM_SWITCH = 4;   // Porterhouse: toggle to GND, closed (LOW) = armed
constexpr int FIRE_BUTTON = 6;  // Porterhouse: push button to GND, pressed = LOW

// OLED (SSD1315, SSD1306-compatible, 128x64)
constexpr int OLED_SDA = 17;
constexpr int OLED_SCL = 18;
constexpr int OLED_RST = 21;

}  // namespace pins
