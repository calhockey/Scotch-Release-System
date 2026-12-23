#pragma once
// Pins for the board this build is for. BOARD_SCOTCH_RECEIVER_SERVO (env
// receiver_servo_board) is the custom receiver board, BOARD_SCOTCH_RECEIVER (env
// receiver_board) its older solenoid version, BOARD_SCOTCH_TRANSMITTER (env transmitter_board)
// the custom transmitter board; without any, the Heltec.

#if defined(BOARD_SCOTCH_RECEIVER)

// Custom receiver board, solenoid version, ESP32-S3-WROOM-1-N8 + E22-900M22S.
// Source: hardware/Receiver/Receiver.kicad_sch.
namespace pins {

// SX1262 inside the E22, on the same pins as the Heltec
constexpr int LORA_NSS = 8;
constexpr int LORA_SCK = 9;
constexpr int LORA_MOSI = 10;
constexpr int LORA_MISO = 11;
constexpr int LORA_RST = 12;
constexpr int LORA_BUSY = 13;
constexpr int LORA_DIO1 = 14;
constexpr int LORA_RXEN = 7;         // HIGH while listening. TXEN is tied to DIO2 on the board
constexpr float LORA_TCXO_V = 1.8f;  // TCXO powered from SX1262 DIO3

// Release. The coil only moves when both outputs have been HIGH; both have
// 100k pull-downs, so they stay off through a reset.
constexpr int SOL_ARM = 4;   // HIGH = 20 V boost charging C19
constexpr int SOL_FIRE = 6;  // HIGH = C19 into the coil
constexpr int CAP_ADC = 16;
constexpr float CAP_DIVIDER = 11.0f;
constexpr int LATCH_SW = 5;  // latch switch to GND, LOW = latched

constexpr int VBAT_ADC = 1;
constexpr float VBAT_DIVIDER = 2.0f;
constexpr int USB_DET = 2;     // HIGH = USB plugged in
constexpr int LED_GREEN = 21;  // HIGH = on
constexpr int LED_RED = 38;    // HIGH = on
constexpr int BUTTON_PRG = 0;  // BOOT button, active LOW

}  // namespace pins

#elif defined(BOARD_SCOTCH_RECEIVER_SERVO)

// Custom receiver board, servo version, ESP32-S3-WROOM-1-N8 + E22-900M22S.
// Source: hardware/ReceiverServo/ReceiverServo.kicad_sch.
namespace pins {

// SX1262 inside the E22, on the same pins as the Heltec
constexpr int LORA_NSS = 8;
constexpr int LORA_SCK = 9;
constexpr int LORA_MOSI = 10;
constexpr int LORA_MISO = 11;
constexpr int LORA_RST = 12;
constexpr int LORA_BUSY = 13;
constexpr int LORA_DIO1 = 14;
constexpr int LORA_RXEN = 7;         // HIGH while listening. TXEN is tied to DIO2 on the board
constexpr float LORA_TCXO_V = 1.8f;  // TCXO powered from SX1262 DIO3

// Release. The servo only moves with all three on. Each has a pull-down, so they
// stay off through a reset. Never use the ESP32's pull-ups on them.
constexpr int SRV_ARM = 4;    // HIGH = 5 V boost on
constexpr int SRV_FIRE = 17;  // HIGH = boost to the servo. Its 10k pull-down also tells the boards apart
constexpr int SRV_PWM = 6;    // servo pulses
constexpr int SRV_FLT = 18;   // LOW = servo switch limiting. Needs the ESP32's pull-up
constexpr int SRV_ADC = 16;
constexpr float SRV_DIVIDER = 2.5f;
constexpr int PWR_HOLD = 48;  // HIGH = 3.3 V stays on however low the battery. Otherwise an input

// Pin sensor (DRV5055A1): 1.65 V with no magnet near
constexpr int HALL_PWR = 47;  // powers the sensor
constexpr int PIN_ADC = 5;

constexpr int VBAT_ADC = 1;
constexpr float VBAT_DIVIDER = 2.0f;
constexpr int USB_DET = 2;     // HIGH = USB plugged in
constexpr int LED_GREEN = 21;  // HIGH = on
constexpr int LED_RED = 38;    // HIGH = on
constexpr int BUTTON_PRG = 0;  // BOOT: no button fitted, only a test pad (TP10)

}  // namespace pins

#elif defined(BOARD_SCOTCH_TRANSMITTER)

// Custom transmitter board, ESP32-S3-WROOM-1-N8 + E22-900M22S + e-paper.
// Source: hardware/Scotch/Scotch.kicad_sch.
namespace pins {

// SX1262 inside the E22, on the same pins as the Heltec
constexpr int LORA_NSS = 8;    // 10k pull-up
constexpr int LORA_SCK = 9;    // shared with the e-paper
constexpr int LORA_MOSI = 10;  // shared with the e-paper
constexpr int LORA_MISO = 11;
constexpr int LORA_RST = 12;
constexpr int LORA_BUSY = 13;
constexpr int LORA_DIO1 = 14;
constexpr int LORA_RXEN = 7;         // HIGH while listening. TXEN is tied to DIO2 on the board
constexpr float LORA_TCXO_V = 1.8f;  // TCXO powered from SX1262 DIO3

// Switches to GND with 10k pull-ups on the board. Plain INPUT only: on a receiver
// board these pins switch the solenoid supply and the coil.
constexpr int ARM_SWITCH = 4;   // toggle, LOW = armed
constexpr int FIRE_BUTTON = 6;  // push button, LOW = pressed

// E-paper, GDEM0154D67WT (SSD1681). Write only, on the radio's SCK and MOSI.
constexpr int EPD_CS = 15;  // 10k pull-up
constexpr int EPD_DC = 16;
constexpr int EPD_RST = 17;   // LOW = reset
constexpr int EPD_BUSY = 18;  // HIGH = busy

constexpr int VBAT_ADC = 1;
constexpr float VBAT_DIVIDER = 2.0f;
constexpr int USB_DET = 5;     // HIGH = USB plugged in
constexpr int LED_GREEN = 21;  // HIGH = on
constexpr int LED_RED = 38;    // HIGH = on
constexpr int BUTTON_PRG = 0;  // BOOT button, active LOW. Inside the case

}  // namespace pins

#else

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

#endif
