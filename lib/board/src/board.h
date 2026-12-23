#pragma once
#include <stdint.h>

#include "board_id.h"
#include "pins.h"

namespace board {

#if defined(BOARD_SCOTCH_RECEIVER)
constexpr logic::BoardKind BUILT_FOR = logic::BoardKind::Receiver;
#elif defined(BOARD_SCOTCH_RECEIVER_SERVO)
constexpr logic::BoardKind BUILT_FOR = logic::BoardKind::ReceiverServo;
#elif defined(BOARD_SCOTCH_TRANSMITTER)
constexpr logic::BoardKind BUILT_FOR = logic::BoardKind::Transmitter;
#else
constexpr logic::BoardKind BUILT_FOR = logic::BoardKind::Heltec;
#endif

// Call before anything touches a pin. Reads GPIO4 and GPIO6 as plain inputs and
// the flash size, and GPIO17 with a pull-up if it looks like a receiver board. Never
// returns on a board this build is not for: on the receiver boards GPIO4 and GPIO6
// work the release.
void requireRightBoard();

enum class FemType { Unknown, KCT8103L, GC1109, E22 };
enum class RxPath { Lna, Bypass };

// Call after requireRightBoard(). Puts every output in its safe state.
void init();

// Front end. detectFem() must run before the radio is initialised.
FemType detectFem();
const char *femName(FemType t);
void femRx(RxPath path);  // set before startReceive()
void femTx();             // set before transmit()
void femOff();            // front end shut down, rail off

// SX1262 power setting that gives roughly `dbmOut` at the antenna port, capped so
// output never exceeds MAX_OUTPUT_DBM (LIPD: 1 W EIRP, ~2 dBi antenna).
constexpr int MAX_OUTPUT_DBM = 28;
int8_t radioPowerFor(int dbmOut);
int estimatedOutputDbm(int8_t radioSetting);

void vext(bool on);
void led(bool on);
bool buttonDown();

// Battery voltage in millivolts. Enables the divider only while reading.
uint16_t batteryMillivolts();

#if defined(BOARD_SCOTCH_RECEIVER)
void redLed(bool on);
uint32_t capMillivolts();  // solenoid capacitor C19
bool latchClosed();        // latch switch: true = latched
#endif

#if defined(BOARD_SCOTCH_RECEIVER_SERVO)
void redLed(bool on);
bool usbPresent();
uint32_t servoSupplyMillivolts();  // the 5 V boost
void hallPower(bool on);           // pin sensor
uint32_t hallMillivolts();         // 1 ms or more after hallPower(true)
// PWR_HOLD: true keeps the 3.3 V supply on while a servo pulls the battery down.
// Otherwise an input, so that the battery cutoff works.
void holdPower(bool on);
#endif

#if defined(BOARD_SCOTCH_TRANSMITTER)
void redLed(bool on);
bool usbPresent();
// Battery flat: everything off until USB is plugged in or the power switch is
// turned off and on. Put the radio and the screen to sleep first. Never returns.
[[noreturn]] void sleepUntilUsb();
#endif

}  // namespace board
