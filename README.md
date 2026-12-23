# Scotch-Release-System (SCOTCH)

SCOTCH lets go of a long highline's curtain line by radio, so nobody has to roll out along the line to unclip it. The highline goes across hanging under the curtain line. Once it is tensioned it holds itself up, with the slack curtain line hanging below it, and the curtain line can drop away. One handheld transmitter arms a row of receivers, checks that every one is ready, and then releases them all together. This repo holds the firmware, the mechanical models, the circuit boards and the phone dashboard.

> **Nothing custom has been built or tested yet (2026-12-23).** The boards, boxes and release are designs checked on the computer. **Do not hang anything over people on it.** See [Where things are up to](#where-things-are-up-to).

| Receiver, while the highline is hauled out | Transmitter |
|---|---|
| ![receiver](docs/images/receiver-pull-pin.png) | ![transmitter](mechanical/transmitter/renders/front_iso.png) |

**Find your way round**

| To read about | Go to |
|---|---|
| The whole project on one page, with 3D models | [Overview page](https://claude.ai/artifact/3gFFGUovGwsLLkc9Qdrbap) (private to Cal) |
| What works, what doesn't and what is next | [Where things are up to](#where-things-are-up-to), [Next](#next) |
| Arming, firing and passing messages along | [How the system works](#how-the-system-works) |
| The release and the receiver's box, with a slow-motion video | [`mechanical/pull-pin/`](mechanical/pull-pin/README.md) |
| The receiver's board | [`hardware/ReceiverServo/`](hardware/ReceiverServo/README.md) |
| The transmitter's board and case | [`hardware/Scotch/`](hardware/Scotch/README.md), [`mechanical/transmitter/`](mechanical/transmitter/README.md) |
| Building and flashing the firmware | [Firmware](#firmware) |
| The phone page | [`dashboard/`](dashboard/README.md) |
| What is left to do | [GitHub issues](https://github.com/calhockey/scotch-release-system/issues) |
| Earlier designs, prototypes and change logs | [Development appendix](docs/development-appendix/README.md) |
| Datasheets and course notes | [`hardware/Scotch/reference/`](hardware/Scotch/reference/README.md) |

**Names.** While the system is in development the two kinds of unit are called the **receiver** (hangs on the curtain line, holds the highline, fires the release) and the **transmitter** (the operator's handheld remote with ARM and FIRE). Their nicknames are **Scotch** (receiver) and **Porterhouse** (transmitter), because the scotch always beats the porterhouse. Some names in the repo are older than that decision:

- `hardware/Scotch/` is the **transmitter** board. `hardware/ReceiverServo/` is the receiver board.
- The `remote` build environment and `src/remote/` are the transmitter, and its Bluetooth name is `SCOTCH Porterhouse`.
- "Scotch" in the code comments means a receiver.
- `hardware/Receiver/`, `mechanical/latch/` and `mechanical/three-ring/` hold earlier designs that are not in the current build. They are described in the [development appendix](docs/development-appendix/README.md).

## The whole system

It has three parts:

1. **The rigging.** A 4 mm HMPE curtain line runs above the highline while it is hauled across. Every 50 m, with a few 100 m gaps in the middle of bigger lines, a roller biner rides on it, and a spliced dogbone (about 400 mm) hangs from the biner down to a receiver box.
2. **The receivers** (the "magic box"). Each one hangs from its dogbone by the attachment point on top and holds the highline by the fibre joint (soft shackles) that already links two highline sections. Inside: the electronics, a LiPo cell, the release and the antenna. A 3 mm Dyneema strop runs from the box down through the soft shackles and back up, and its end eye sits on a steel [pull-out pin](mechanical/pull-pin/README.md) worked by a small servo. A line needs one every 50 m (see [How many receivers](#how-many-receivers)).
3. **The transmitter.** The operator holds a remote with an ARM switch and a FIRE button. It talks to every receiver over LoRa.

**Range.** The first lines are 200 m to 1 km, but lines of 1 km and more are expected (the highline world record is 4 km). The target for the radio link is therefore about **5 km**, the farthest a receiver could be from the transmitter. With the antennas chosen, the estimate is 3 to 4.5 km at today's radio setting and about 5 km at slower ones. Nothing has been measured yet, see [Radio link budget](#radio-link-budget).

### How a release goes

![While hauling out, before the release, and clipped for the derig](mechanical/pull-pin/positions.jpg)

1. **Holding.** While the highline is hauled across, the curtain line is on top and each receiver holds the highline below it by the strop. A spring keeps the pin in, so this needs no power. Once the highline is tight it sits on top, with each box upside down under its shackle and the slack curtain line below. Receivers only listen; they never transmit on their own.
2. **Arm.** The operator flips ARM. The transmitter sends ARM to every receiver and waits until each one answers "armed" with its battery voltage. A unit that can't hear the transmitter is asked through one of its neighbours. If any unit stays silent, FIRE is blocked.
3. **Fire.** Once the ARMED light is on, the operator holds FIRE for 1 s. The transmitter sends a countdown to a release instant about 3 s ahead and repeats it, so every unit fires at the same moment (within about 1 ms) even if it missed a packet.
4. **Release.** Each receiver's servo pulls its pin sideways. The curtain line and boxes fall and leave the strop's eye behind, and each strop runs out through its soft shackle after them. The highline stays up, with only its own fibre joints on it. Each unit reports FIRED back, which means that its pin moved, not that the box was seen to fall. If the electronics fail, a red knob on the side of the box pulls the same pin by hand.
5. **Retrieve.** The boxes are still on the curtain line, so hauling it in brings them back. The plan is a stopper at the far end that collects them into a stack at the near end. That plan was made before the release sequence was corrected, so check it against a line that has dropped.
6. **Derig.** To hang the highline from the curtain line again, pass the strop's eye back through the shackle and clip a carabiner through the eye and round the strop's own long leg (Cal, 2026-12-23: a carabiner is preferred). It needs no pin, servo or battery. See [Reattaching](mechanical/pull-pin/README.md#reattaching).

> **A clipped box can't release, by radio or by the knob.** Its pin can still read as home, so it could arm and even report FIRED. Take every carabiner off before relying on the release again.

### Design rules

- Fail-secure: losing power or a flat battery never opens a release. Only a signed, armed FIRE does, or the red knob pulled by hand.
- The release happens after the highline is tensioned, with little load on the receivers (Cal, 2026-12-23). They are designed to hold 1,000 N, but not to let go under a heavy load.
- Nothing metal stays on the highline, and the release must not damage either line (no burn wire). The release is reset by hand each time.
- Every command is signed with a per-kit key and carries a sequence number, so other kits, stray packets and replayed recordings are ignored.
- Radio link aimed at about 5 km.
- Target of at least a week per charge on a receiver; every reply carries its battery voltage.
- Keep the receiver box as small as possible (the model is 65 wide × 74 tall × 54 mm deep, plus the knob and the antenna's dome), hanging symmetrically, with nothing on it that can snag.
- Every made part is 3D printed or bought from AliExpress and similar shops (Cal, 2026-12-23).
- Enclosures are 3D printed, most likely in light-coloured PETG (ASA also works). Never metal or carbon-filled, which would block or detune the antennas. A printed shell is cheap to reprint after an impact.
- The boxes don't need to be waterproof (Cal, 2026-12-23).
- Both units use the same antenna, a 54 mm stub (Taoglas TI.08.C.0111). It is inside the box on the receiver and on an SMA socket on the transmitter.

## Where things are up to

**As of 2026-12-23, nothing custom has been built.** The boards and boxes are designs checked on the computer; no release, box or custom board has been made or measured.

| Part | Status | Where |
|---|---|---|
| Shared firmware (radio, arming, firing, passing messages along) | Written, all unit tests pass. Bench test of the full arm/fire flow still to do, on [Heltec development boards](docs/development-appendix/heltec-prototype.md) | [Firmware](#firmware), `lib/`, `src/`, `test/` |
| Receiver firmware | Written, compiles for the ESP32, unit tests pass. **Not yet flashed or run on a board**, and never tried with a real servo or pin sensor | `receiver_servo_board` in `platformio.ini`, [how it arms](#custom-receiver-board-how-it-arms) |
| Transmitter firmware | Written, compiles for the ESP32, unit tests pass. **Not yet flashed or run on a board**, and never tried with a real screen | `transmitter_board` in `platformio.ini`, [how it works](#custom-transmitter-board-screen-lights-and-buttons) |
| Phone dashboard | Working (Web Bluetooth, status only) | [`dashboard/`](dashboard/README.md) |
| Receiver release | **A plain pull-out pin** worked by a servo (Cal, 2026-12-23). Modelled, not tested. The [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX) comes first | [`mechanical/pull-pin/`](mechanical/pull-pin/README.md) |
| Receiver box | Drawn around the pin, with print files. Not printed. By estimate the printed front holds 1,000 N, but a poor print could break at about 830 N, so load test every one | [`mechanical/pull-pin/`](mechanical/pull-pin/README.md#the-box) |
| Transmitter box | Modelled, with the inspection's faults fixed. Not printed | [`mechanical/transmitter/`](mechanical/transmitter/README.md) |
| Transmitter board | v0.2, with every review finding that needed a board change fixed. Order files ready, not ordered or built. **Don't use v0.1 order files** | [`hardware/Scotch/`](hardware/Scotch/README.md), [`STATUS.md`](hardware/Scotch/STATUS.md) |
| Receiver board | v0.2.1, laid out with order files ready, not built. It fits the pull-out pin's box. **Don't order it until the hand test and a servo test pass, and never from v0.1 or v0.2 files**: by calculation v0.1 would not have switched on, and v0.2 could read a half-pulled pin as home | [`hardware/ReceiverServo/`](hardware/ReceiverServo/README.md) |
| Board reviews | The transmitter's is up to date with v0.2. The receiver board has had the same fixes, but no full review of its own | [`hardware/reviews/`](hardware/reviews/) |
| Retrieval | Open. The stopper and haul-in above are the current plan, to be checked against a dropped line; hauling could be by hand or a drill-driven reel | |

Earlier designs that are not in the current build are in the [development appendix](docs/development-appendix/README.md).

## How the system works

### The big picture

One handheld **transmitter** talks over LoRa to the **receivers**. Each receiver hangs from the 4 mm curtain line on a dogbone and roller biner, and holds one attachment point of the highline. On command, once the highline is tight, it lets go and the curtain line falls away with the receivers still on it. The highline stays up with nothing left on it. A 1 km line needs up to 19, and the firmware handles 80 (4 km).

```mermaid
flowchart LR
    OP(["Operator"]) --> TX["Transmitter<br/>handheld remote<br/>screen, ARM switch, FIRE button"]
    TX <-. "LoRa 915-928 MHz<br/>signed commands + acks" .-> R1
    TX <-. " " .-> R2
    TX <-. " " .-> RN
    subgraph ROD["Curtain line (4 mm HMPE)"]
        direction LR
        R1["Receiver 1"] --- R2["Receiver 2"] --- RN["Receiver N<br/>(up to 19 on 1 km)"]
    end
    R1 -- "holds / releases" --> HL[["Highline webbing"]]
    R2 -- "holds / releases" --> HL
    RN -- "holds / releases" --> HL
```

### How many receivers

Receivers sit every 50 m, with a few 100 m gaps in the middle of bigger lines (Cal, 2026-12-23). Each 100 m gap saves one receiver.

| Line | Receivers, all gaps 50 m |
|---|---|
| 200 m | 3 |
| 500 m | 9 |
| 1 km | 19 |
| 4 km | 79 |

The firmware handles up to **80 receivers, a line of 4 km** with every gap 50 m. Number them 1, 2, 3 and so on **in order along the line**, with no gaps: each one answers in a time slot set by its ID, and one that can't hear the transmitter is reached through the nearest number first. The build stops if the ID list is too long, repeats an ID or has one above 80.

There is no time limit on arming. The more receivers there are, and the worse the signal, the longer the ARMED light takes to come on. These times are simulated at SF9, allowing 0.5 s for each receiver to get ready to fire, not measured:

| Receivers | ARMED light on, no lost packets | Typical, 1 packet in 10 lost each way |
|---|---|---|
| 9 (500 m) | 3 s | 4 s |
| 19 (1 km) | 6 s | 10 s |
| 40 (2 km) | 12 s | 20 s |
| 79 (4 km) | 24 s | 50 s |

A slower radio setting (SF10 to SF12) makes all of these longer.

The transmitter's screen lists the receivers that most need attention first (faults and failures). The phone page and the `s` console command list them all.

### Releasing: arm, then fire

The transmitter has two controls: an **ARM switch** and a **FIRE button**. The operator picks a target with a tap of FIRE while ARM is off (ALL, or one receiver for testing and retries), and flips ARM on. The transmitter asks every targeted receiver to arm and keeps asking the ones that haven't answered. **When all of them have confirmed, the ARMED light comes on, and only then does FIRE work.** The operator then holds FIRE for 1 s, whenever they are ready (Cal, 2026-12-23: no fixed time limit).

While the light is on, the transmitter keeps checking each receiver, about every 10 s on a short line and every 40 s on a 4 km one. If one stops answering five times in a row, or says it is no longer armed, the light goes off and FIRE is refused until it confirms again. Switching ARM off disarms everyone, and the transmitter repeats DISARM to any receiver that doesn't confirm it.

An armed receiver that hears nothing from the transmitter for 2 minutes disarms itself, in case the transmitter breaks, goes flat or goes out of range. This never limits the operator while the transmitter is working. **There is no timer for a forgotten ARM switch:** the line stays armed until ARM is switched off.

All receivers get their release signal at the same instant. The servo then takes a moment to pull the pin, and how much that varies between units hasn't been measured. FIRE carries a countdown: the transmitter picks a release moment about 3 s ahead and repeats FIRE until then, each copy carrying the time left, so a receiver that missed the first copy still releases with the others (within about 1 ms). A receiver that hears no copy does not fire and shows as FAILED. Every command is signed with the kit key and carries a sequence number, so stray packets, other people's kit and replayed recordings are ignored.

```mermaid
sequenceDiagram
    actor Op as Operator
    participant TX as Transmitter
    participant R1 as Receiver 1
    participant R2 as Receiver 2
    Op->>TX: tap FIRE: select target (ALL / R1 / R2 ...)
    Op->>TX: ARM switch on
    TX->>R1: ARM
    TX->>R2: ARM
    R1-->>TX: STATUS armed + battery mV (own time slot)
    R2-->>TX: STATUS armed + battery mV (own time slot)
    Note over TX: no answer: keep asking (FAILED after 5, fire stays blocked)
    Note over TX: every target armed: ARMED light on, screen shows HOLD FIRE
    Op->>TX: hold FIRE button 1 s, when ready
    Note over TX: release instant set 3 s ahead
    loop until just before the release instant
        TX->>R1: FIRE (id, ms left)
        TX->>R2: FIRE (id, ms left)
    end
    Note over R1,R2: both release at the same instant
    R1-->>TX: FIRED + lowest battery (own time slot)
    R2-->>TX: FIRED + lowest battery (own time slot)
    Note over TX: missing FIRED: PING asks for state, then FIRED or FAILED
    Op->>TX: ARM switch off (disarms if not fired)
```

Each receiver only ever does one of three things:

```mermaid
stateDiagram-v2
    [*] --> HOLDING: power on (never fires on boot)
    HOLDING --> ARMED: ARM
    ARMED --> HOLDING: DISARM, or no contact for 2 min
    ARMED --> RELEASED: FIRE
    RELEASED --> HOLDING: RESET after the release is reset by hand
```

### When a receiver can't hear the transmitter

Receivers pass messages along as a backup (Cal, 2026-12-23).

1. **Direct first.** The transmitter asks every receiver itself, three times.
2. **Through a neighbour.** If one stays silent, the transmitter asks a receiver that does answer, nearest number first, to repeat ARM to it and send its answer back. Once a way works, it is kept until ARM goes off.
3. **FIRE** still goes out to everyone. Each copy also names one helper, which repeats it with the countdown worked out again, so everyone still releases at the same instant.
4. **ARM off** goes out through the helpers too.

```mermaid
sequenceDiagram
    participant TX as Transmitter
    participant R6 as Receiver 6
    participant R7 as Receiver 7 (can't hear TX)
    TX-xR7: ARM (three tries, no answer)
    TX->>R6: ARM for 7, please pass it on
    R6->>R7: the same ARM
    R7-->>R6: armed
    R6-->>TX: receiver 7 is armed
    Note over TX: all confirmed: ARMED light on
    TX->>R6: FIRE to everyone, 6 repeats it
    R6->>R7: the same FIRE, with the time left now
    Note over R6,R7: release at the same instant
```

A passed-on message gets the same checks as a direct one. It keeps the transmitter's sequence number and is signed, so an old or repeated copy is ignored, and a receiver that hears both copies acts on one. A helper repeats a message once, drops it if the transmitter has said something newer, and doesn't change its own state. FIRE still needs every receiver to have confirmed, and a receiver that nobody can reach still blocks it.

Limits:

- **One hop.** The helper must hear the transmitter itself. A message isn't passed from helper to helper.
- **Up to 4 helpers at once at SF9**, 2 at SF10, 1 at SF11 and none at SF12, because their FIRE copies have to fit in the countdown.
- **The countdown is longer with 2 or more helpers**: 4.6 s with 2, 6.7 s with 3, 8.9 s with 4, instead of 3 s.
- **Arming takes longer.** Simulated at SF9:

| Line | ARMED light on, no lost packets | Typical, 1 packet in 10 lost each way |
|---|---|---|
| 19 receivers, 1 blocked | 10 s | 15 s |
| 19 receivers, 6 blocked | 28 s | 40 s |
| 79 receivers, 5 blocked | 46 s | 95 s |
| 79 receivers, 20 blocked | 2 min | 4 min |

In the simulation every receiver released on the same millisecond. On real radios each repeat may add a few milliseconds, which hasn't been measured. Passing along costs a receiver nothing while it waits: helpers only send while the line is armed, and the 30 s poll is never passed along, so a blocked receiver shows as not heard until ARM goes on.

The radio format changed with this (protocol version 2). **Flash the transmitter and every receiver together**: units with older firmware ignore the new ones, so FIRE stays blocked.

Receivers never transmit unprompted. The transmitter polls them (every 30 s while its screen is on) and shows each one's state, battery, signal strength and time since last heard.

### Radio messages

Every message is at most 27 bytes: version, type, kit ID, sender, receiver, a sequence number that is never reused, an optional helper, up to 8 bytes of content, and an 8-byte HMAC-SHA256 signature made with the kit key. The exact layout is in [`lib/proto/src/packet.h`](lib/proto/src/packet.h).

| Message | From | What it does |
|---|---|---|
| PING | transmitter | Asks for a STATUS |
| STATUS | receiver | State, battery voltage, signal strength, fault flags |
| ARM / DISARM | transmitter | Arms or disarms; the receiver answers with STATUS |
| FIRE | transmitter | Sets the release instant, with the time left in each copy |
| FIRED | receiver | The release has fired, with the battery voltage before it and the lowest during it |
| RESET | transmitter | Back to holding, after the release is reset by hand |

### Radio link budget

Both units use the 54 mm TI.08.C.0111 stub. It is small and hard to snag, but about 3 dB weaker at each end than the 198 mm whip considered first, and the receiver's is inside the box, which is assumed to cost another 3 to 10 dB.

Over flat ground the reflection off the ground matters more than free-space loss: at 5 km, with the transmitter held at 1.5 m and the receiver hanging at 3 m, the path loses about 135 dB (free space alone would be 106 dB). With 22 dBm out and 10 dB kept spare, that gives:

| LoRa setting (125 kHz) | Estimated range, flat ground |
|---|---|
| SF9 (what the firmware uses) | about 3 to 4.5 km |
| SF10 | about 3.5 to 5.3 km |
| SF12 | about 4.7 to 7 km |

A slower setting makes every packet longer, so the reply slots and the FIRE repeats stretch too. **These are estimates, not measurements.** A line strung high over a gorge should do better than flat ground; trees or a ridge in the way will do worse. The [range test](docs/development-appendix/comms-poc-design.md#9-test-plan) picks the final setting. If the range falls short, the 198 mm whip (Taoglas TI.92.2113) screws onto the transmitter's same socket.

Australian LIPD rules cap output at 1 W EIRP (28 dBm conducted with a 2 dBi antenna).

## Custom boards

Two KiCad 10 projects: the **transmitter** in [`hardware/Scotch/`](hardware/Scotch/README.md) and the **receiver** in [`hardware/ReceiverServo/`](hardware/ReceiverServo/README.md). They share one core: an ESP32-S3-WROOM-1, an Ebyte E22-900M22S LoRa module (SX1262), USB-C charging and a buck-boost 3.3 V supply. Both are laid out and have JLCPCB order files; neither has been ordered. The design notes and reasons for each part choice are in those READMEs. The diagram shows both boards, with the parts only one of them has labelled.

```mermaid
flowchart LR
    USB["USB-C<br/>flash, serial, charge"] --> ESD["USBLC6-2SC6<br/>ESD"]
    ESD -- "VBUS" --> CHG["MCP73831<br/>LiPo charger<br/>303 mA"]
    ESD -- "VBUS via Schottky" --> VSYS(("V_SYS"))
    CHG --> BAT["1S LiPo"]
    BAT -- "P-FET load share<br/>(off while USB is in)" --> VSYS
    VSYS --> BB["TPS63802<br/>buck-boost 3V3"]
    BB --> MCU["ESP32-S3-WROOM-1"]
    BB --> E22["E22-900M22S<br/>SX1262, 22 dBm"]
    ESD -- "D+ / D- (IO20 / IO19)" --> MCU
    MCU -- "SPI + NSS 8, RST 12,<br/>BUSY 13, DIO1 14, RXEN 7" --> E22
    E22 --> ANT(("915 MHz antenna<br/>via IPX"))
    BAT -. "1M/1M divider, IO1" .-> MCU
    MCU --- LED["Green LED IO21<br/>Red LED IO38"]
    MCU -- "receiver" --> REL["5 V servo boost IO4, power switch IO17<br/>servo pulses IO6, pin sensor IO5"]
    MCU -- "transmitter" --> TXIO["ARM IO4, FIRE IO6<br/>1.54 in e-paper IO15-18"]
```

What is on them:

- **Radio:** E22-900M22S module. It switches its own TX path (DIO2 to TXEN); firmware drives RXEN on IO7.
- **Power:** a TPS63802 buck-boost holds 3.3 V down to a nearly flat cell, where an LDO would sag below about 3.6 V. A load-sharing power path lets the board run from USB with no battery fitted, for serial monitoring on the bench.
- **USB:** native USB on the ESP32-S3 handles flashing and the serial console, with BOOT (IO0) and RESET (EN) buttons. No USB-UART chip.
- **Indicators:** green and red LEDs on both units. Red only ever means "live" (armed or firing).
- **Transmitter screen:** a Good Display GDEM0154D67WT 1.54" e-paper panel, the −25 °C wide-temperature version, sharing SCK and MOSI with the radio. It holds its last screen with no power and is readable in sun; 0.3 s partial refresh is quick enough for the FIRE countdown.
- **Receivers** have no screen. They add a 5 V servo supply, which is off except for about 0.8 s during a release, and a magnetic sensor that sees whether the pin is home. The boost, the power switch and the servo pulses must all be right before the servo can move, and all three are off while the ESP32 starts.
- **Battery:** both use the same 1500 mAh 1S LiPo (803450, with its own protection board).

### Custom board pin map

ESP32-S3-WROOM-1 pins, checked against the datasheet v1.8, Table 3-1. Design notes for each pin are in the [transmitter](hardware/Scotch/README.md#pin-map) and [receiver](hardware/ReceiverServo/README.md#pins-only-this-board-uses) board READMEs.

**Both units**

| Block | Signal | GPIO | Module pin | Notes |
|---|---|---|---|---|
| Power | 3V3 | – | 2 | From the TPS63802 |
| Power | GND | – | 1, 40, 41 | 41 is the exposed pad |
| Reset | EN | EN | 3 | 10 k / 1 µF + RESET button |
| Boot | BOOT | IO0 | 27 | Strapping pin, button to GND |
| USB-C | USB_D− | IO19 | 13 | Through the USBLC6-2SC6 at the connector |
| USB-C | USB_D+ | IO20 | 14 | Through the USBLC6-2SC6 at the connector |
| USB-C | VBUS | – | – | To the MCP73831 charger and, through the Schottky, to V_SYS. Not to an MCU pin |
| USB-C | CC1 / CC2 | – | – | Each 5.1 k to GND |
| Battery | BATT_ADC | IO1 | 39 | 1 M / 1 M divider + 100 nF |
| LoRa (E22) | LORA_NSS | IO8 | 12 | 10 k pull-up |
| LoRa (E22) | LORA_SCK | IO9 | 17 | |
| LoRa (E22) | LORA_MOSI | IO10 | 18 | |
| LoRa (E22) | LORA_MISO | IO11 | 19 | |
| LoRa (E22) | LORA_RST | IO12 | 20 | |
| LoRa (E22) | LORA_BUSY | IO13 | 21 | |
| LoRa (E22) | LORA_DIO1 | IO14 | 22 | IRQ, can wake from deep sleep |
| LoRa (E22) | LORA_RXEN | IO7 | 7 | |
| LoRa (E22) | LORA_TXEN | – | – | Tied to the E22's own DIO2 |
| LEDs | LED_GREEN | IO21 | 23 | |
| LEDs | LED_RED | IO38 | 31 | |

**Receiver only**

| Block | Signal | GPIO | Module pin | Notes |
|---|---|---|---|---|
| Release | SRV_ARM | IO4 | 4 | Starts the 5 V servo boost, pull-down |
| Release | SRV_FIRE | IO17 | 10 | Servo power switch. Its 10 k pull-down also tells firmware which board this is |
| Release | SRV_PWM | IO6 | 6 | Servo pulses, lifted to 5 V, pull-down |
| Release | SRV_FLT | IO18 | 11 | Low when the servo switch is limiting. Needs the ESP32's own pull-up |
| Release | SRV_ADC | IO16 | 9 | Boost voltage × 0.4 |
| Release | PWR_HOLD | IO48 | 25 | High during a release, so a sagging battery can't switch the board off |
| Pin sensor | PIN_ADC | IO5 | 5 | Magnetic sensor: how far the pin has moved |
| Pin sensor | HALL_PWR | IO47 | 24 | Powers the sensor while it is read |
| USB | USB_DET | IO2 | 38 | High when USB is plugged in |

**Transmitter only**

| Block | Signal | GPIO | Module pin | Notes |
|---|---|---|---|---|
| Switches | ARM_SW | IO4 | 4 | Toggle to GND, 1 k + clamp |
| Switches | FIRE_SW | IO6 | 6 | Push button to GND, 1 k + clamp |
| USB | USB_DET | IO5 | 5 | High when USB is plugged in |
| E-paper display | EPD_CS | IO15 | 8 | 10 k pull-up |
| E-paper display | EPD_DC | IO16 | 9 | |
| E-paper display | EPD_RST | IO17 | 10 | |
| E-paper display | EPD_BUSY | IO18 | 11 | |
| E-paper display | EPD_SCLK / EPD_SDI | IO9 / IO10 | 17 / 18 | Shares the LoRa SCK and MOSI lines |

Avoid IO3, IO45, IO46 (strapping) and IO35 to IO37 (PSRAM on R8 modules). IO43/IO44 are UART0, on test pads for debugging. Spare on both: IO39 to IO42, plus IO2, IO47 and IO48 on the transmitter and IO15 on the receiver. The receiver also brings out IO37, which is free there because its module has no PSRAM.

The transmitter's build is `transmitter_board` and the receiver's is `receiver_servo_board`. Two rules to keep when changing the transmitter's:

- Read ARM and FIRE as plain inputs. The board has its own 10 k pull-ups, and the ESP32's pull-ups on those pins would switch on the release supply and its driver if the build ever ran on a receiver board.
- Never refresh the screen while the radio is sending or waiting for a reply, because the screen's boost converter is 4.8 mm from the radio.

## Firmware

### Layout

One PlatformIO project, shared libraries, one build per role. The arm/fire logic lives in `lib/logic` with no hardware code, so the native tests run it, including a simulated radio channel with dropped packets.

```mermaid
flowchart TB
    subgraph ENVS["PlatformIO environments (platformio.ini)"]
        RM["transmitter_board<br/>src/remote<br/>transmitter: switches, screen"]
        RX["receiver_servo_board<br/>src/receiver<br/>receiver: pin sensor, servo"]
        NT["native<br/>test/<br/>unit + simulated-channel tests"]
    end
    subgraph LIBS["lib/"]
        BOARD["board<br/>pins, front-end modes,<br/>battery, LEDs"]
        LOGIC["logic<br/>receiver and transmitter<br/>state machines, countdown"]
        PROTO["proto<br/>packet format, HMAC tag,<br/>replay protection, airtime"]
        LINK["link<br/>radio setup, signed send,<br/>receive with RX-done time"]
    end
    EXT["RadioLib (SX1262)"]
    RM --> LOGIC
    RX --> LOGIC
    RM --> LINK
    RX --> LINK
    LOGIC --> PROTO
    LINK --> PROTO
    LINK --> BOARD
    LINK --> EXT
    NT --> LOGIC
    NT --> PROTO
```

### Phone dashboard

The transmitter also advertises over Bluetooth LE as **SCOTCH Porterhouse**. `dashboard/index.html` is a Web Bluetooth page (Chrome on Android, Bluefy on iPhone) that shows every receiver's online status, battery, state and signal, from the transmitter's poll table. Status only: arming and firing stay on the switches. See `dashboard/README.md`.

### Toolchain

PlatformIO (VS Code extension or `pip install platformio`), Arduino framework, RadioLib for the SX1262.

```sh
pio run -e transmitter_board               # compile, flash nothing
pio run -e transmitter_board -t upload     # build and flash the transmitter
pio run -e receiver_servo_board -t upload  # build and flash a receiver
pio device monitor                         # serial console, 115200 baud
pio test -e native                         # unit tests on the laptop
```

`pio run` compiles the firmware into `.pio/build/` and, the first time, downloads the ESP32 compiler and libraries. It only touches a board if you add `-t upload`. With no `-e` it builds `bringup`, a Heltec board check, so always name the build you want. The builds also need `include/secrets.h`, see [Setting up a kit](#setting-up-a-kit).

If upload can't find the board, put it in its bootloader and upload again. On the transmitter, hold BOOT, tap RESET and release BOOT (both are inside the case). The receiver has no buttons, so join TP10 to GND while switching it on.

### Environments

| Env | What it is |
|---|---|
| `transmitter_board` | The transmitter in `hardware/Scotch`: e-paper screen, red and green lights. Compiles, not yet run on hardware |
| `receiver_servo_board` | The receiver in `hardware/ReceiverServo`: a servo pulls the pin, no screen. Compiles, not yet run on hardware |
| `native` | Unit tests on the laptop |

The `bringup`, `remote`, `receiver` and `receiver_board` builds are for the [Heltec boards](docs/development-appendix/heltec-prototype.md) and the [solenoid receiver](docs/development-appendix/solenoid-receiver-board.md), not the current build.

Every build checks which board it is on before it drives or pulls any pin (flash size, then the resistors on GPIO4 and GPIO6). On the wrong one it stops and prints `STOPPED: this firmware is for the ...`. This matters because GPIO4 and GPIO6 are switches on the transmitter but drive the release on a receiver. GPIO17 then tells the current receiver board from the earlier solenoid one, so neither receiver build runs on the other's board.

### Custom receiver board: how it arms

Build `receiver_servo_board`. It has not run on a board yet. The rules are in `lib/logic/src/servo_release.h`.

1. **ARM** is refused unless the pin is home, the battery is at 3.6 V or more and the 5 V servo supply works. The servo gets no power. While armed, the pin is checked every second, so pulling the knob disarms the box.
2. **FIRE** powers the servo for 0.8 s, straight to the release angle. With the power off again, it checks that the pin is out. If not, it tries twice more, without going back in between.
3. **After a release** the arm stays there, holding the pin out. It never goes home by itself, not even at power-up.

**On the transmitter:** `FIRED` means that the pin came out, not that the box fell. `FAILED` after a release means that the pin is still in: switch ARM off and on to try again, or pull the knob. `FIX PIN` means that the pin isn't home or its sensor isn't set up. `FAULT` means that the 5 V supply is wrong.

> **A box with its derig carabiner on still arms and reports `FIRED`, but can't release.** The board can't see the carabiner. Take every one off first.

**Sending the arm home** (proposed, [Cal to confirm](https://github.com/calhockey/scotch-release-system/issues/43)): pull the knob out onto its post, then **plug a USB cable in, out and in again within 5 seconds**. The red light is on while the arm moves. Plugging in once to charge does nothing, and neither does this if the box is armed or its pin is home. The board has no button fitted. `reset` on the USB console does the same.

**Setting up a new box** (USB console, 115200 baud):

| Type | What it does |
|---|---|
| `id 1` | This receiver's number |
| `reset` | Sends the arm home. Fit the arm on the servo after this. The first time, do it before the strop is on the pin |
| `servo 667 2333` | The home and release pulses in microseconds, if the arm needs adjusting. Swap them if it turns the wrong way. Moves nothing |
| `pin home`, `pin out` | Stores the sensor's reading with the pin fully in, and with the knob pulled out. It won't arm until both are stored |
| `pin`, `s` | Shows the pin, servo, supply and battery |
| `boost` | 5 V supply on for 10 s with the servo off, to measure at TP12 |

**Check on the first board:** slide the pin out slowly and type `pin`. By calculation it stops reading home at about 3.4 mm, before its tip leaves the far cheek at 4.3 mm. The cord comes free later, at about 8.4 to 9.5 mm. On a v0.2 board or older, a pin 6 mm out could still read as home.

> **Never flash `receiver_board` on this board.** That build is for the older [solenoid board](docs/development-appendix/solenoid-receiver-board.md#solenoid-supply-and-driver). It now stops if it finds itself on the wrong one, but builds from before 2026-12-24 don't: they would report "armed" and never release.

### Custom transmitter board: screen, lights and buttons

![The e-paper screens](docs/images/transmitter-screens.png)

These pictures come from the firmware's own drawing code (`python3 tools/screen_preview/preview.py out.png`), not from a real screen. The headline turns white on black whenever a receiver may be armed. With more than 7 receivers it lists the 6 that most need attention.

**Buttons.** BOOT is inside the case, so FIRE also picks the target. With ARM off, a tap goes to the next one (ALL, then each receiver) and a 1 s hold goes back to ALL. With ARM on it only fires. A press doesn't count if ARM is moved during it.

**Lights.**

| Light | Means |
|---|---|
| Red, steady | ARMED: every target has confirmed, FIRE works |
| Red, flashing | Releasing |
| Green, flashing | Arming, disarming, or checking who released |
| Green, a blip every 5 s | On, nothing armed by this transmitter |

**When the screen refreshes.** Only in a gap in the radio traffic, and the radio waits the 0.3 s it takes. FIRE never waits, so the screen doesn't change during the countdown; the red light flashes instead, and the screen says FIRED at the release. A new headline or target shows at the next gap, other words at most every 4 s, and battery and signal numbers every 3 minutes. Good Display asks for 3 minutes between updates to make the screen last, and a full refresh (2 s, it flashes) after 5 quick ones. The full ones wait until ARM is off or the release is done, and 10 s have passed. If the screen stops answering, everything else carries on without it.

**Flat battery.** Below 3.25 V on three readings in a row, with ARM off and USB unplugged, it shows FLAT and switches off until USB is plugged in. It never does this while a receiver may be armed.

### Setting up a kit

1. Generate the kit key once: `python3 tools/gen_secrets.py`. It writes `include/secrets.h` (gitignored). Every board in the kit must be flashed from the same file.
2. Flash `receiver_servo_board` to each receiver, open the monitor and type `id 1`, `id 2`, ... (one ID per unit, stored in flash). Then set up its servo and pin sensor, see [how it arms](#custom-receiver-board-how-it-arms).
3. List the IDs (1 to 80, no gaps) in `RECEIVER_IDS` in `src/remote/main.cpp` and flash `transmitter_board` to the transmitter.

Console commands: transmitter `arm`, `disarm`, `fire`, `ping`, `t` (target), `w <dBm>`, `s`, `rot` (turn the e-paper image a quarter); receiver `id <n>`, `s`, and the ones for [setting up a new box](#custom-receiver-board-how-it-arms).

## Reference material

Datasheets for the custom board's parts and Dr Michael P. Hayes' ENCE461 *High-Speed Digital Design* lecture notes, which the PCB design cites throughout, are in [`hardware/Scotch/reference/`](hardware/Scotch/reference/README.md). Its README lists which part each file covers.

## Next

Everything left to do is in the [GitHub issues](https://github.com/calhockey/scotch-release-system/issues), with labels for the receiver, transmitter, firmware, radio and safety. In short:

1. **Receiver:** do the hand test ([#37](https://github.com/calhockey/scotch-release-system/issues/37)), then repeat it with a real servo ([#38](https://github.com/calhockey/scotch-release-system/issues/38)). Print the rest of the box and order the board only after both pass.
2. **Transmitter:** order the v0.2 board and a screen ([#47](https://github.com/calhockey/scotch-release-system/issues/47)), and print the case ([#49](https://github.com/calhockey/scotch-release-system/issues/49)).
3. **Firmware and radio:** choose how to send the servo arm home ([#43](https://github.com/calhockey/scotch-release-system/issues/43)), bench test arming and firing ([#50](https://github.com/calhockey/scotch-release-system/issues/50)), and raise the transmit power ([#51](https://github.com/calhockey/scotch-release-system/issues/51)) before any range test. Every build starts at 0 dBm.
4. **Before any use over people:** load test every box to 1,000 N ([#41](https://github.com/calhockey/scotch-release-system/issues/41)) and have a qualified person review the system ([#57](https://github.com/calhockey/scotch-release-system/issues/57)).
