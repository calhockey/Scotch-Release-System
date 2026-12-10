// Porterhouse: the handheld remote. Not written yet. See README for the plan.
#include <Arduino.h>

#include "board.h"

void setup() {
  board::init();
  Serial.begin(115200);
}

void loop() {
  Serial.println("Porterhouse (remote): not implemented yet, flash the bringup env");
  delay(5000);
}
