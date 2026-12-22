#pragma once
// The release output. On the Heltec it is one GPIO into a MOSFET; on the custom
// receiver board it is a 20 V supply that has to charge before it can fire.
#include <stdint.h>

namespace output {

#if defined(BOARD_SCOTCH_RECEIVER)
constexpr uint32_t PULSE_MS = 80;  // the capacitor has given the coil most of its energy by then
#else
constexpr uint32_t PULSE_MS = 200;
#endif

void begin();  // outputs off

// Tell it every loop whether the receiver is ARMED. On the receiver board this
// charges the solenoid capacitor and keeps it charged; false stops the supply.
void arm(bool armed);

bool charged();         // a FIRE may be accepted
uint8_t statusFlags();  // proto::STATUS_FLAG_* for the next STATUS

// What went wrong if the supply failed since the last call, else nullptr.
const char *takeFault();

void fire(bool on);  // the release itself: on for PULSE_MS, then off
void print();        // one line for the serial console

}  // namespace output
