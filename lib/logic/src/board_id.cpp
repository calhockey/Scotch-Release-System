#include "board_id.h"

namespace logic {

const char *boardName(BoardKind k) {
  switch (k) {
    case BoardKind::Unknown: return "unknown board";
    case BoardKind::Heltec: return "Heltec V4";
    case BoardKind::Transmitter: return "transmitter board";
    case BoardKind::Receiver: return "solenoid receiver board";
    case BoardKind::ReceiverServo: return "servo receiver board";
  }
  return "?";
}

BoardKind identifyBoard(uint8_t flashCode, bool gpio4High, bool gpio6High, bool gpio17PulledUp) {
  constexpr uint8_t FLASH_8MB = 0x17, FLASH_16MB = 0x18;
  if (flashCode == FLASH_16MB) return BoardKind::Heltec;
  if (flashCode != FLASH_8MB) return BoardKind::Unknown;
  if (gpio4High || gpio6High) return BoardKind::Transmitter;
  return gpio17PulledUp ? BoardKind::Receiver : BoardKind::ReceiverServo;
}

}  // namespace logic
