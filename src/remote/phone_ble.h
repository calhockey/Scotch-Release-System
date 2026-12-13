#pragma once
// Bluetooth LE link from the Porterhouse to the phone dashboard.
// Protocol and record layout: lib/logic/src/phone_status.h.
#include <stdint.h>

#include "phone_status.h"

namespace phoneble {

void begin(const char *deviceName);
bool connected();

// Ask for a full snapshot (summary + every node) to be sent.
void requestSnapshot();

// Call every loop. Sends at most one queued record per call, spaced so the
// stack never has to buffer a burst.
void loop(uint32_t nowMs, const logic::RemoteLogic &remote, const phone::RemoteInfo &info);

// True once per CMD_PING written by the phone (rate limited).
bool takePingRequest(uint32_t nowMs);

}  // namespace phoneble
