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
    bool high4 = digitalRead(4) == HIGH, high6 = digitalRead(6) == HIGH, high17 = true;
    if (logic::identifyBoard((uint8_t)jedec, high4, high6, true) == logic::BoardKind::Receiver) {
      // Which receiver board? On the servo one this pin is the servo's power switch,
      // with 10k to ground: the pull-up only lifts it to about 0.6 V, and the servo
      // supply that feeds the switch is off.
      pinMode(17, INPUT_PULLUP);
      delay(2);
      high17 = digitalRead(17) == HIGH;
      pinMode(17, INPUT);
    }
    logic::BoardKind k = logic::identifyBoard((uint8_t)jedec, high4, high6, high17);
    if (k == BUILT_FOR) return;
    if (!announced) Serial.begin(115200);
    announced = true;
    Serial.printf("STOPPED: this firmware is for the %s, but this looks like the %s (flash ID %06lX).\n",
                  logic::boardName(BUILT_FOR), logic::boardName(k), (unsigned long)jedec);
    if (BUILT_FOR == logic::BoardKind::Transmitter && (k == logic::BoardKind::Receiver || k == logic::BoardKind::ReceiverServo))
      Serial.println("If this is the transmitter: let go of FIRE, or switch ARM off, and it will start.");
    delay(2000);
  }
}

}  // namespace board
