#pragma once
#include <stdint.h>

#include "pins.h"

namespace board {

enum class FemType { Unknown, KCT8103L, GC1109 };
enum class RxPath { Lna, Bypass };

// Call first in setup(). Puts every output in its safe state.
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

}  // namespace board
