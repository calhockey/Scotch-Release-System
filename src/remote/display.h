#pragma once
// The transmitter's screen: an OLED on the Heltec, e-paper on the custom board.
#include <stdint.h>

#include "remote_logic.h"
#include "remote_panel.h"

namespace display {

// After radiolink::begin(): the e-paper shares the radio's SPI bus.
void begin();

// Every loop, before the radio may send. The e-paper decides for itself when to
// refresh. fireDown: the FIRE button is pressed.
void loop(uint32_t nowMs, const logic::RemoteLogic &remote, const logic::PanelInfo &info, bool fireDown);

// The e-paper is refreshing: don't send. (Its supply is noisy, and next to the radio.)
bool busy();

void print();  // one line for the serial console

#if defined(BOARD_SCOTCH_TRANSMITTER)
// Quarter turns between the panel's own top and the top of the image as it is held.
// The case holds the panel with its ribbon on the left. 3 is worked out on paper from
// that, and a real screen may prove it wrong: console command `rot` turns it.
constexpr uint8_t DEFAULT_TURNS = 3;
void setRotation(uint8_t turns);

// The last thing on the screen before switching off. Waits for it to finish.
void showFlatBattery(uint16_t batteryMv);
#endif

}  // namespace display
