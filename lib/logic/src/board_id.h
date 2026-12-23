#pragma once
// Which board is the firmware running on? Free of hardware so it runs in native tests.
//
// GPIO4 and GPIO6 mean opposite things on the custom boards: on the transmitter
// they read the ARM switch and FIRE button, on the receivers they work the release.
// The wrong firmware must find that out before it touches them.
#include <stdint.h>

namespace logic {

enum class BoardKind : uint8_t { Unknown, Heltec, Transmitter, Receiver, ReceiverServo };
const char *boardName(BoardKind k);

// flashCode: last byte of the flash chip's JEDEC ID (0x17 = 8 MB, 0x18 = 16 MB).
// gpio4High, gpio6High: levels read as plain inputs, no internal pulls.
// gpio17PulledUp: level of GPIO17 with the ESP32's own pull-up on. The servo receiver
// board holds it low with 10k; on the solenoid one it isn't connected. Without this
// the solenoid build would say "armed" on a servo board and never release. Only
// matters when both others read low.
// A transmitter with ARM on and FIRE held at power-up looks like a receiver, so
// the transmitter firmware keeps asking until one of them is let go.
BoardKind identifyBoard(uint8_t flashCode, bool gpio4High, bool gpio6High, bool gpio17PulledUp);

}  // namespace logic
