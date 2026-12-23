#include <Arduino.h>
#include <esp_flash.h>

#include "board.h"

namespace board {

void requireRightBoard() {
  bool announced = false;
  for (;;) {
    // Plain inputs, no internal pulls: a pull-up alone is enough to switch the
    // receiver board's 20 V supply and coil driver on.
    pinMode(4, INPUT);
    pinMode(6, INPUT);
    delay(5);
    uint32_t jedec = 0;
    esp_flash_read_id(esp_flash_default_chip, &jedec);
    logic::BoardKind k = logic::identifyBoard((uint8_t)jedec, digitalRead(4) == HIGH, digitalRead(6) == HIGH);
    if (k == BUILT_FOR) return;
    if (!announced) Serial.begin(115200);
    announced = true;
    Serial.printf("STOPPED: this firmware is for the %s, but this looks like the %s (flash ID %06lX).\n",
                  logic::boardName(BUILT_FOR), logic::boardName(k), (unsigned long)jedec);
    if (BUILT_FOR == logic::BoardKind::Transmitter && k == logic::BoardKind::Receiver)
      Serial.println("If this is the transmitter: let go of FIRE, or switch ARM off, and it will start.");
    delay(2000);
  }
}

}  // namespace board
