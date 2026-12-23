# Curtain rod remote release: comms proof of concept design

Date: 2026-12-09
Status: approved; firmware written and unit tested, bench and field tests (section 9) still to do. Updated 2026-12-12: two physical switches on the remote and synchronised release (sections 7.4 and 7.6). Later decisions are listed just below; the numbered sections are the original design.

## Updates since this design (2026-12-23)

The protocol, arm/fire flow and test plan below still stand and are implemented in this repo. These decisions came later and change parts of the context:

- **Names.** During development the remote is the **transmitter** and the receivers stay **receivers** (nicknames Porterhouse and Scotch). The code keeps the `remote` environment name.
- **Range.** Lines of 1 km and more are expected (the world record is 4 km), so the target is now about **5 km**, not the 200 to 1000 m in sections 1 and 9. The range test should go past 1 km once the custom boards exist.
- **Number of receivers.** Receivers sit every 50 m, with a few 100 m gaps in the middle of bigger lines, so a 1 km line needs up to 19, not "at least five". The firmware handles 80 (4 km). See the [main README](../../README.md#how-many-receivers).
- **Arming.** The 30 s arm window in section 7 is gone (Cal, 2026-12-23). The ARMED light comes on when every target has confirmed, and FIRE works for as long as they all stay confirmed. A receiver disarms itself only after 2 minutes without contact. See the [main README](../../README.md#releasing-arm-then-fire).
- **Passing messages along.** A receiver that can't hear the transmitter is reached through one that can, as a backup to the direct link. This adds an optional `via` byte after the sequence number and a "passed on" bit in the type byte (sections 7.3 and 7.4), makes the protocol version 2, and makes STATUS and FIRED carry the sequence number of the command they answer. See the [main README](../../README.md#when-a-receiver-cant-hear-the-transmitter).
- **Antennas and link budget.** Both units use a 54 mm Taoglas TI.08.C.0111 stub, inside the box on the receiver. Section 7.2's 60 dB margin at 1 km is free space only. Allowing for ground reflection and these antennas, flat-ground range is estimated at 3 to 4.5 km at SF9 and about 5 km at SF10 to SF12. Not measured. See the [main README](../../README.md#radio-link-budget). The range test should include SF12.
- **Release mechanism.** No longer a non-goal. Since 2026-12-23 the receiver is designed around a plain [pull-out pin](../../mechanical/pull-pin/README.md): a servo pulls it sideways and the strop's eye drops off. It releases after the highline is tensioned, so the highline stays up and the curtain line falls. FIRED means that the pin moved, not that the box fell, and a box clipped for the derig can't release even though its pin can read as home. It has not been bench-tested. Section 3 of this design drives only a test load, which is still what the Heltec builds do. The solenoid latch in [`mechanical/latch/`](../../mechanical/latch/README.md) is the fallback.
- **Solenoid supply.** This applies to receiver board v0.2 only; the [servo board](../../hardware/ReceiverServo/README.md) has a 5 V servo supply instead. v0.2 fires from a capacitor at 19.7 V. ARM charges it, and the receiver answers "armed" only once it is charged (about half a second), usually before its turn to answer; if not, the transmitter asks again. The pulse is 80 ms there and 200 ms on the Heltec. STATUS has two new flags: supply fault, and capacitor still live.
- **Battery.** Both units use a 1500 mAh cell, not 3000 mAh (sections 5 and 7.7). In LNA bypass that is about 1.5 weeks on the Heltec, still above the 1 week target; light sleep should add margin.
- **Custom PCBs.** No longer a non-goal: a transmitter board (`hardware/Scotch/`) and a receiver board (`hardware/ReceiverServo/`), each an ESP32-S3-WROOM-1 + Ebyte E22-900M22S with USB-C charging and a TPS63802 buck-boost. Both are laid out and neither has been ordered. An older solenoid receiver board is in `hardware/Receiver/`. They have no KCT8103L front end, so the LNA/bypass modes in section 5 apply to the Heltec only. The transmitter gets a 1.54" e-paper screen and both units get green and red LEDs; receivers have no screen.
- **Enclosures.** 3D printed, most likely in PETG (not metal, not carbon-filled).
- **Front-end pins.** Section 5's open question is settled: VFEM_Ctrl is GPIO7 and CPS is driven by the SX1262's DIO2.
- **Phone dashboard.** The transmitter also serves a Bluetooth LE status feed to a Web Bluetooth page (`dashboard/`). Status only; arming and firing stay on the switches. This relaxes the "no Wi-Fi and Bluetooth features" non-goal for the transmitter only.
- **Not built yet:** range test mode and its log (7.6), light sleep on the receivers (7.5).

## 1. Intent

Prove the radio link for remotely releasing highline attachment points from a curtain rod line, before committing to any end-product hardware. One handheld remote must be able to command receivers 200 to 1000 m away to fire their release, and must know for certain which receivers fired.

The end-product hardware is not decided. This build only has to answer: does the link work reliably at real gap lengths, how much power does a listening receiver really use, and what does the operator flow feel like.

Hardware for this phase: three Heltec WiFi LoRa 32 V4.3.1 boards (ESP32-S3R2, SX1262, KCT8103L front end, 0.96" OLED). One remote, two receivers. More receivers later; the real system needs at least five.

## 2. Goals

1. The remote sends a release command to one receiver or several; each targeted receiver fires its release output and confirms.
2. The remote always shows each receiver's state: holding, armed or released, battery, signal strength, time since last heard.
3. A receiver runs at least 7 days on one battery while listening.
4. Built-in range test mode that measures link margin at real gap lengths.
5. Going from 2 to 5 or more receivers needs configuration only, no code changes.

## 3. Non-goals for this phase

- The solenoid driver and the release mechanism. The receiver drives a MOSFET into a test load (LED and resistor).
- Wake on radio. It is phase 2 on the same hardware (section 8).
- Custom PCB, enclosure, certification.
- Wi-Fi and Bluetooth features.

## 4. Anti-goals (a failure even if everything else works)

- A release that happens without a deliberate operator action: a stray packet, another LoRa user, a bumped button, a reboot, a brownout or a flat battery.
- The remote showing "released" for a receiver that did not fire, or not knowing either way.
- A receiver acting on a command from someone else's kit.
- Losing power releasing the line. The mechanism must hold by default; the firmware never fires on boot.

## 5. Constraints

**Radio rules (Australia).** LIPD class licence, 915 to 928 MHz, 1 W EIRP maximum, peak power spectral density at most 25 mW per 3 kHz. At 125 kHz bandwidth that allows the full 1 W. The stock antenna is about 2 dBi, so conducted output must stay at or below 28 dBm.

**V4.3.1 front end (KCT8103L).** Control nets on the schematic: PA_CSD, PA_CTX, PA_CPS, plus VFEM_Ctrl which switches the front end's power rail. Known from MeshCore's V4.3 support: CSD is GPIO2 (high = enabled), CTX is GPIO5. Heltec's mode table:

| Mode | CSD | CTX | CPS |
|---|---|---|---|
| Transmit | 1 | 1 | 1 |
| Receive through front-end LNA | 1 | 0 | any |
| Receive, LNA bypassed | 1 | 1 | 0 |

The GPIOs for CPS and VFEM_Ctrl on V4.3.1 are not confirmed (GPIO46 was CPS on V4.2 but V4.3.1 frees it as a user pin). **First bring-up task: confirm these from the V4.3.1 schematic's ESP32 pin list or from the Heltec Arduino framework's LNA option code.**

The SX1262 power setting is not the antenna power: the front end adds gain (MeshCore reports a setting of 10 giving about 22 dBm). Use Heltec's measured setting-to-output table and cap the setting so output stays at or below 28 dBm.

**Measured listening current on V4.3** (EasySkyMesh firmware): about 13 mA with the front-end LNA on, about 5.8 mA with it bypassed. This is why receivers run in bypass mode.

**Board pins (plain V4, S3R2).** LoRa: NSS 8, SCK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14. Battery: drive ADC_Ctrl GPIO37 high, read GPIO1, VBAT = ADC volts x 4.9. Vext (OLED power) GPIO36. LED GPIO35. PRG button GPIO0. OLED I2C and the SX1262 TCXO voltage (1.8 V on DIO3 on the V3) to be confirmed against the V4.3.1 schematic at bring-up.

**Batteries.** 1S LiPo, about 3000 mAh per receiver, 1000 mAh or more for the remote, SH1.25 2-pin plugs (check polarity).

**Development machine.** Cal's Mac.

## 6. Approaches considered

1. **All V4, always listening first, wake on radio later (chosen).** Same board everywhere, one codebase, screens on the receivers help during range tests. Proves the link fastest. Wake on radio is a later firmware change on the same hardware.
2. **All V4, wake on radio from the start.** Same hardware, smaller batteries sooner, but the radio link and the power saving would be debugged at the same time.
3. **V4 remote with CubeCell receivers.** Smallest and cheapest receivers with the lowest sleep current, but two codebases and a quirky Arduino core, for a sleep-current advantage a one-week target does not need.

Cal picked option 1. Reason: a one-week battery target is met by always listening on a 3000 mAh cell, so the extra complexity of options 2 and 3 buys nothing yet.

## 7. Design

### 7.1 Toolchain and code layout (Claude's call)

PlatformIO in VS Code on the Mac, Arduino framework, RadioLib for the SX1262. RadioLib rather than Heltec's own LoRa library because it runs on any SX1262 hardware the end product might use and it already supports duty-cycled receive for phase 2. One git repo, three build environments: `remote`, `receiver`, and `native` (unit tests on the laptop).

```
curtain-release/
  platformio.ini         envs: remote, receiver, native
  lib/board/             V4.3.1 pins, front-end modes, battery read, display power
  lib/proto/             packet format, authentication, replay protection
  lib/link/              radio setup, send with retries, matching acknowledgements
  src/remote/main.cpp
  src/receiver/main.cpp
  test/                  native unit tests for proto and both state machines
  tools/                 range-test log parser (Python)
  secrets.h.example      kit key template; real secrets.h is gitignored
```

### 7.2 Radio settings (starting point, all configurable)

- One fixed channel between 915.2 and 927.8 MHz, picked after a quick scan for local traffic (Meshtastic is common in the band).
- LoRa SF9, 125 kHz bandwidth, coding rate 4/5, 16-symbol preamble, non-default sync word, CRC on, explicit header.
- A 24-byte packet at SF9 takes about 240 ms on air. At 1 km line of sight, free-space loss is about 92 dB, so even 20 dBm output leaves around 60 dB of margin. The range test sweeps SF7 to SF10 to choose the final setting.
- Transmit power: lowest setting on the bench, about 20 dBm output to start in the field, never above 28 dBm output.

### 7.3 Packet format

| Field | Bytes | Notes |
|---|---|---|
| version | 1 | protocol version |
| type | 1 | see 7.4 |
| kit ID | 2 | rejects other kits cheaply before checking the tag |
| source | 1 | 0 = remote, 1 to 254 = receivers |
| destination | 1 | 255 = all receivers |
| sequence | 4 | sender's counter, never reused |
| payload | 0 to 8 | depends on type |
| auth tag | 8 | HMAC-SHA256 over all previous bytes with the kit key, truncated |

Maximum 26 bytes. The kit key (128-bit) lives in the gitignored `secrets.h` for this phase.

**Replay protection.** Each receiver keeps the last accepted sequence number from the remote and rejects anything not higher. Receivers save it to flash whenever they accept an ARM, FIRE or RESET (rare events), so a rebooted receiver can't be fooled by a recorded old command. The remote stores its counter in flash, reserving blocks of 100 at boot so the counter never goes backwards after a reset without writing flash on every packet.

**Kit key and IDs.** A small script generates a random kit ID and key into `secrets.h`; every board in a kit is built with the same file. Each receiver's ID is set once over the serial console and saved in flash, so one receiver build serves every unit.

### 7.4 Messages

| Type | Direction | Effect |
|---|---|---|
| PING | remote to one or all | receiver replies STATUS |
| STATUS | receiver to remote | state, battery mV, RSSI and SNR of the packet it is answering, low-battery flag, firmware version |
| ARM | remote to one or all | opens a 30 s arm window; receiver replies STATUS (armed) |
| DISARM | remote to one or all | closes the window |
| FIRE | remote to one or all | acted on only if armed and inside the window; carries a countdown (ms until release). Every receiver that hears it, on the first send or a repeat, schedules its pulse for the same instant, then replies FIRED |
| FIRED | receiver to remote | battery mV before the pulse and the lowest reading during it |
| RESET | remote to one | sets a released receiver back to holding after the mechanism is re-latched |

**Operator flow (Cal's decisions: target all or one; arm, then fire).**

1. Select the target: ALL (the normal case) or a single receiver (testing and retries).
2. Arm with the ARM switch. Every targeted receiver must answer ARMED with its battery reading; this is also the sync step, where the remote confirms it can reach every receiver. The screen shows each one's result.
3. Fire with the FIRE button within the 30 s window. All targeted receivers release at the same instant (see synchronised release below). Each receiver's FIRED or FAILED shows on screen as it comes in.
4. If the window runs out, every receiver disarms itself; nothing fires.

Claude's call: firing ALL is blocked unless every targeted receiver armed. Releasing only some attachment points could leave the highline half held, so if one doesn't arm, the operator sees which one and decides: fix it and re-arm, or target receivers one at a time.

**Synchronised release (Cal, 2026-12-12: all receivers must release at the same time).** Retrying a plain FIRE would let a receiver that missed the first send release seconds after the others, which could leave the line half held. So FIRE carries a countdown instead: the remote picks a release instant about 3 s ahead, then sends FIRE repeatedly to the targeted receivers during that lead time, each copy carrying the milliseconds left. A receiver takes the end of the received packet (its RX-done interrupt) as the time reference, so each copy points every receiver to the same instant; LoRa airtime is fixed for a given packet size, and the remote subtracts it. Clock drift over 3 s is microseconds, so receivers release within about 1 ms of each other. No clock sync is needed beyond this. A receiver that hears no FIRE copy before the instant does not fire; its FIRED never arrives and the remote shows it as FAILED (and the line may be half held, which the operator sees at once). The lead time and number of repeats are configurable; 3 s fits about 8 SF9 repeats. Receivers stay silent during the countdown and send FIRED in their time slots after the release.

**Acknowledgements and retries.** Every command expects a reply. When several receivers answer one broadcast, each replies in its own time slot (slot = receiver ID x (airtime + 50 ms)) so replies don't collide. The remote retries each receiver that didn't answer, up to 5 attempts, then marks it FAILED on screen. A repeated FIRE with the same sequence number is answered again but does not pulse again. FIRE to a receiver already released gets a STATUS reply and no pulse.

Receivers never transmit unprompted. That keeps the channel quiet and saves power; the remote polls when it is on.

### 7.5 Receiver behaviour

- **Boot:** the release output is driven low before anything else, with a pull-down resistor on the MOSFET gate so it stays off during reset. State starts as HOLDING. A reboot never fires.
- **Listening:** SX1262 in continuous receive with the front end in LNA-bypass mode. ESP32 in light sleep, woken by DIO1 (GPIO14); front-end control pins held during sleep. OLED powered off through Vext. Target: 8 mA or less average while listening (light sleep is the starting choice because it keeps state in RAM and wakes fast; switch to deep sleep only if measurement shows light sleep misses the target).
- **Fire:** output high for 200 ms (configurable), battery sampled throughout the pulse, then output low and FIRED sent.
- **Battery:** read every 10 minutes and on every STATUS. Divider enabled only while reading. Low-battery flag below 3.5 V.
- **Local button:** short press turns the OLED on for 10 s showing ID, state, battery and last signal. Long press re-latches (RESET) after the mechanism has been re-armed by hand.

### 7.6 Remote behaviour

- **Screen:** one row per known receiver: ID, state, battery percent, RSSI/SNR, seconds since last heard.
- **Polling:** every 30 s while the screen is on, and on demand.
- **Controls (Cal, 2026-12-12: two switches on the remote).** An ARM switch and a separate FIRE button, wired to free GPIOs with internal pull-ups (pins chosen at bring-up from the V4 header). Proposed: ARM is a latching toggle with a guard; switching it on arms the selected target, switching it off disarms. FIRE is a momentary push button, held for 1 s, accepted only while ARM is on and every target has answered ARMED. If the 30 s arm window runs out, the receivers disarm and the operator must switch ARM off and on again. A switch already on at power-up is ignored until it has been seen off. The PRG button stays as target select (short press cycles ALL, R1, R2, ...). A serial console mirrors every action for bench work (ping, arm, fire, disarm, reset, range test).
- **Range test mode:** pings one receiver every 2 s; shows and logs both-way RSSI/SNR and packet loss. Log stored in flash with a test label, dumped over USB afterwards and parsed by `tools/`.

### 7.7 Battery budget (receiver, listening)

| Mode | Current | Per week |
|---|---|---|
| Front-end LNA bypassed (planned) | about 5.8 mA | about 975 mAh |
| Front-end LNA on (fallback) | about 13 mA | about 2200 mAh |
| Release pulses | negligible with a pulse-to-trip latch | |

A 3000 mAh cell gives about 3 weeks in bypass mode and a full week even in the fallback.

## 8. Phase 2 (not in this build): wake on radio

RadioLib's duty-cycled receive with a long preamble from the remote, ESP32 woken by DIO1. Measure the real average and decide whether smaller receiver batteries are worth the added latency. VFEM_Ctrl may let the front end be powered down between listen windows.

## 9. Test plan

1. **Bring-up, each board:** flash, OLED, battery reading against a multimeter, confirm front-end pin mapping and modes, radio init, lowest-power link at 1 m.
2. **Unit tests (native):** encode and decode; tag rejects a wrong key and any flipped byte; replay rejected; arm window expiry; duplicate FIRE handling; countdown maths (every FIRE copy schedules the same instant); slot timing.
3a. **Synchronised release (bench):** two receivers' outputs on a two-channel scope or logic analyser; 20 FIREs with one receiver forced to miss the first copy. Pass: outputs rise within 5 ms of each other every time.
3. **Bench functional:** ping, arm, fire and acknowledge with both receivers; retries with one receiver unplugged; broadcast to both; a packet signed with a different kit key is ignored; reboot a receiver while armed and confirm it comes back HOLDING and does not fire.
4. **Power:** receiver current from the battery through a multimeter, LNA bypassed and on. Then a 24 h run logging battery voltage.
5. **Range:** line of sight at 200, 500 and 1000 m, plus one obstructed case. At each point 50 pings, SF7, SF9 and SF10, two power levels. Pass: every FIRE transaction completes within 3 attempts at 1000 m, with at least 20 dB of margin above the sensitivity for the chosen SF.
6. **Week soak:** receiver holding and listening on battery for 7 days with the remote polling hourly; on day 7 it must still answer, arm and fire.

## 10. Left to the builder

- Exact retry timing, slot guard, arm window and pulse length defaults (all configurable).
- Channel choice after the local scan.
- Light versus deep sleep after measurement.
- PlatformIO board definition (Heltec package or generic ESP32-S3 with pin overrides).

## 11. Calls Claude made (check these)

- PlatformIO and RadioLib rather than Arduino IDE and Heltec's library.
- SF9 start point; HMAC-SHA256 truncated to 8 bytes for authentication.
- Receivers stay silent unless asked.
- Receivers run with the front-end LNA bypassed.
- Range log stored on the remote and downloaded afterwards.
- One shared key per kit, generated by script; receiver IDs set over serial and stored in flash.
- Firing ALL is blocked unless every targeted receiver armed.
- Remote controls: latching guarded ARM toggle plus a momentary FIRE button held 1 s; PRG selects the target (replaces the single-button scheme, per Cal's two-switch request).
- Synchronised release by a countdown in repeated FIRE packets rather than clock sync; about 3 s lead time.
