#pragma once
// Which board is the firmware running on? Free of hardware so it runs in native tests.
//
// GPIO4 and GPIO6 mean opposite things on the two custom boards: on the
// transmitter they read the ARM switch and FIRE button, on the receiver they
// turn on the 20 V supply and the coil. The wrong firmware must find that out
// before it touches them.
#include <stdint.h>

namespace logic {

enum class BoardKind : uint8_t { Unknown, Heltec, Transmitter, Receiver };
const char *boardName(BoardKind k);

// flashCode: last byte of the flash chip's JEDEC ID (0x17 = 8 MB, 0x18 = 16 MB).
// gpio4High, gpio6High: levels read as plain inputs, no internal pulls.
// A transmitter with ARM on and FIRE held at power-up looks like a receiver, so
// the transmitter firmware keeps asking until one of them is let go.
BoardKind identifyBoard(uint8_t flashCode, bool gpio4High, bool gpio6High);

}  // namespace logic
