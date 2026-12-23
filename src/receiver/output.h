#pragma once
// The release. On the Heltec it is one GPIO into a MOSFET. On the servo receiver board
// a servo pulls a pin (output_servo.cpp). On the older solenoid board it is a 20 V
// supply that has to charge before it can fire.
#include <stdint.h>

namespace output {

#if defined(BOARD_SCOTCH_RECEIVER_SERVO)
// Moves for 0.8 s, and up to three times: see done().
#elif defined(BOARD_SCOTCH_RECEIVER)
constexpr uint32_t PULSE_MS = 80;  // the capacitor has given the coil most of its energy by then
#else
constexpr uint32_t PULSE_MS = 200;
#endif

void begin();  // outputs off

// Tell it every loop whether the receiver is ARMED. On the solenoid board this
// charges the capacitor and keeps it charged; false stops the supply. On the servo
// board it checks the pin, the battery and the servo's supply. Nothing moves.
void arm(bool armed);

bool charged();         // a FIRE may be accepted
uint8_t statusFlags();  // proto::STATUS_FLAG_* for the next STATUS

// What went wrong if it could not arm since the last call, else nullptr.
const char *takeFault();

void look();  // a STATUS is about to go out: check the pin again, if there is one

// The release itself: on, wait until done(), then off.
void fire(bool on);
bool done(uint32_t startedMs);
bool worked();  // servo board: the sensor saw the pin come out. Others can't tell
bool onTime();  // finished when the other receivers do, so the FIRED slots still line up

// Send the servo arm home. Only ever for a person at the box. True if this board has
// one: takeReset() then says when it is done.
bool askReset();
bool takeReset();

bool command(const char *line);  // extra console commands: true if it was one
const char *help();
void print();       // for the serial console
void printNotes();  // anything it has to say since the last call

}  // namespace output
