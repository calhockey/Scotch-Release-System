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
| The older solenoid receiver, kept as the fallback | [`mechanical/latch/`](mechanical/latch/README.md), [`hardware/Receiver/`](hardware/Receiver/README.md) |
| The three-ring release the pin replaced | [`mechanical/three-ring/`](mechanical/three-ring/README.md) |
| Datasheets and course notes | [`hardware/Scotch/reference/`](hardware/Scotch/reference/README.md) |

**Names.** While the system is in development the two kinds of unit are called the **receiver** (hangs on the curtain line, holds the highline, fires the release) and the **transmitter** (the operator's handheld remote with ARM and FIRE). Their nicknames are **Scotch** (receiver) and **Porterhouse** (transmitter), because the scotch always beats the porterhouse. Some names in the repo are older than that decision:

- `hardware/Scotch/` is the **transmitter** board. `hardware/ReceiverServo/` is the receiver board, and `hardware/Receiver/` is its older solenoid version.
- The `remote` build environment and `src/remote/` are the transmitter, and its Bluetooth name is `SCOTCH Porterhouse`.
- "Scotch" in `mechanical/latch/` and in the code comments means a receiver.

## The whole system

It has three parts:

1. **The rigging.** A 4 mm HMPE curtain line runs above the highline while it is hauled across. Every 50 m, with a few 100 m gaps in the middle of bigger lines, a roller biner rides on it, and a spliced dogbone (about 400 mm) hangs from the biner down to a receiver box.
2. **The receivers** (the "magic box"). Each one hangs from its dogbone by the attachment point on top and holds the highline by the fibre joint (soft shackles) that already links two highline sections. Inside: the electronics, a LiPo cell, the release and the antenna. A 3 mm Dyneema strop runs from the box down through the soft shackles and back up, and its end eye sits on a steel [pull-out pin](mechanical/pull-pin/README.md) worked by a small servo. The proof of concept has two receivers; a real line needs one every 50 m (see [How many receivers](#how-many-receivers)).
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
| Firmware for the Heltec boards | Written, all unit tests pass. Bench test of the full arm/fire flow still to do | [Firmware](#firmware), `lib/`, `src/`, `test/` |
| Firmware for the servo receiver board | Written, compiles for the ESP32, unit tests pass. **Not yet flashed or run on a board**, and never tried with a real servo or pin sensor | `receiver_servo_board` in `platformio.ini`, [how it arms](#custom-receiver-board-how-it-arms) |
| Firmware for the custom transmitter board | Written, compiles for the ESP32, unit tests pass. **Not yet flashed or run on a board**, and never tried with a real screen | `transmitter_board` in `platformio.ini`, [how it works](#custom-transmitter-board-screen-lights-and-buttons) |
| Phone dashboard | Working (Web Bluetooth, status only) | [`dashboard/`](dashboard/README.md) |
| Receiver release | **A plain pull-out pin** worked by a servo (Cal, 2026-12-23), in place of the three rings. Modelled, not tested. The [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX) comes first | [`mechanical/pull-pin/`](mechanical/pull-pin/README.md) |
| Receiver box | Drawn around the pin, with print files. Not printed. By estimate the printed front holds 1,000 N, but a poor print could break at about 830 N, so load test every one | [`mechanical/pull-pin/`](mechanical/pull-pin/README.md#the-box) |
| Transmitter box | Modelled, with the inspection's faults fixed. Not printed | [`mechanical/transmitter/`](mechanical/transmitter/README.md) |
| Transmitter board | v0.2, with every review finding that needed a board change fixed. Order files ready, not ordered or built. **Don't use v0.1 order files** | [`hardware/Scotch/`](hardware/Scotch/README.md), log in [`STATUS.md`](hardware/Scotch/STATUS.md) |
| Receiver board | Servo version v0.2.1, laid out with order files ready, not built. It fits the pull-out pin's box. **Don't order it until the hand test and a servo test pass, and never from v0.1 or v0.2 files**: by calculation v0.1 would not have switched on, and v0.2 could read a half-pulled pin as home | [`hardware/ReceiverServo/`](hardware/ReceiverServo/README.md) |
| Solenoid latch | The fallback, kept in the repo. It has [three faults still open](mechanical/latch/README.md#known-faults): release margin, hook strength and no sear sensor | [`mechanical/latch/`](mechanical/latch/README.md), [`BOM.md`](mechanical/latch/BOM.md) |
| Solenoid receiver board | The fallback (its own v0.2). Don't order it | [`hardware/Receiver/`](hardware/Receiver/README.md) |
| Board reviews | The transmitter's is up to date with v0.2. The other covers the solenoid receiver board. The findings that also apply to the servo board are fixed in its v0.2, but it has had no full review of its own | [`hardware/reviews/`](hardware/reviews/) |
| Original comms design | Approved 2026-12-09, notes updated 2026-12-23 | [`docs/design/2026-12-09-comms-poc-design.md`](docs/design/2026-12-09-comms-poc-design.md) |
| Retrieval | Open. The stopper and haul-in above are the current plan, to be checked against a dropped line; hauling could be by hand or a drill-driven reel | |

Development runs in two hardware stages:

1. **Proof of concept on Heltec WiFi LoRa 32 V4.3.1 boards** (one transmitter, two receivers). `bringup`, `remote` and `receiver` target these.
2. **Two custom boards**, transmitter and receiver, sharing one core: an ESP32-S3-WROOM-1 with an Ebyte E22-900M22S LoRa module (SX1262), USB-C charging and a buck-boost 3.3 V supply. The transmitter adds a 1.54" e-paper screen; the receiver adds the release drive and has no screen. The LoRa pins match the Heltec's, so the radio code carries over. See [Custom boards](#custom-boards).

## How the system works

### The big picture

One handheld **transmitter** talks over LoRa to the **receivers**. Each receiver hangs from the 4 mm curtain line on a dogbone and roller biner, and holds one attachment point of the highline. On command, once the highline is tight, it lets go and the curtain line falls away with the receivers still on it. The highline stays up with nothing left on it. The proof of concept is 1 transmitter and 2 receivers; a 1 km line needs up to 19, and the firmware handles 80 (4 km).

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

There is no time limit on arming. The more receivers there are, and the worse the signal, the longer the ARMED light takes to come on. These times are simulated at SF9 with the solenoid board's 0.5 s capacitor charge, not measured:

| Receivers | ARMED light on, no lost packets | Typical, 1 packet in 10 lost each way |
|---|---|---|
| 9 (500 m) | 3 s | 4 s |
| 19 (1 km) | 6 s | 10 s |
| 40 (2 km) | 12 s | 20 s |
| 79 (4 km) | 24 s | 50 s |

A slower radio setting (SF10 to SF12) makes all of these longer.

With more than 5 receivers the Heltec screen shows the 4 that most need attention (faults and failures first) and a count of the rest. The phone page and the `s` console command list them all.

### Releasing: arm, then fire

The transmitter has two controls: an **ARM switch** and a **FIRE button**. The operator picks a target with a tap of FIRE while ARM is off (ALL, or one receiver for testing and retries; PRG does the same on the Heltec), and flips ARM on. The transmitter asks every targeted receiver to arm and keeps asking the ones that haven't answered. **When all of them have confirmed, the ARMED light comes on, and only then does FIRE work.** The operator then holds FIRE for 1 s, whenever they are ready (Cal, 2026-12-23: no fixed time limit).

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
    Note over R1,R2: both release at the same instant, output fires (200 ms pulse on the Heltec)
    R1-->>TX: FIRED + battery during pulse (own time slot)
    R2-->>TX: FIRED + battery during pulse (own time slot)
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

### Radio link budget

Both units use the 54 mm TI.08.C.0111 stub. It is small and hard to snag, but about 3 dB weaker at each end than the 198 mm whip considered first, and the receiver's is inside the box, which is assumed to cost another 3 to 10 dB.

Over flat ground the reflection off the ground matters more than free-space loss: at 5 km, with the transmitter held at 1.5 m and the receiver hanging at 3 m, the path loses about 135 dB (free space alone would be 106 dB). With 22 dBm out and 10 dB kept spare, that gives:

| LoRa setting (125 kHz) | Estimated range, flat ground |
|---|---|
| SF9 (what the firmware uses) | about 3 to 4.5 km |
| SF10 | about 3.5 to 5.3 km |
| SF12 | about 4.7 to 7 km |

A slower setting makes every packet longer, so the reply slots and the FIRE repeats stretch too. **These are estimates, not measurements.** A line strung high over a gorge should do better than flat ground; trees or a ridge in the way will do worse. The range test (comms design, section 9) picks the final setting. If the range falls short, the 198 mm whip (Taoglas TI.92.2113) screws onto the transmitter's same socket.

Australian LIPD rules cap output at 1 W EIRP (28 dBm conducted with a 2 dBi antenna).

## Proof-of-concept hardware (Heltec)

Every unit, transmitter and receiver, is the same Heltec WiFi LoRa 32 V4.3.1. The receiver adds a release driver on GPIO6: a MOSFET into a test LED for the bench. The release itself will be driven by the custom board.

```mermaid
flowchart LR
    BAT["1S LiPo<br/>1500 mAh receiver<br/>1000 mAh+ transmitter"] --> PWR["Board power"]
    BAT -. "divider, ADC_Ctrl GPIO37<br/>read on GPIO1" .-> MCU

    subgraph HELTEC["Heltec WiFi LoRa 32 V4.3.1"]
        MCU["ESP32-S3R2<br/>16 MB flash, 2 MB PSRAM"]
        RADIO["SX1262 LoRa radio<br/>TCXO 1.8 V on DIO3"]
        FEM["KCT8103L front end<br/>PA + LNA"]
        OLED["0.96 in OLED<br/>SSD1315, I2C"]
        UI["PRG button GPIO0, LED GPIO35<br/>Transmitter: ARM switch GPIO4, FIRE button GPIO6<br/>Receiver: release output GPIO6"]
        MCU -- "SPI: NSS 8, SCK 9, MOSI 10, MISO 11<br/>RST 12, BUSY 13, DIO1 14 IRQ" --> RADIO
        RADIO -- "RF + DIO2 to CPS (TX/RX switch)" --> FEM
        MCU -- "VFEM_Ctrl 7, CSD 2, CTX 5" --> FEM
        MCU -- "SDA 17, SCL 18, RST 21<br/>power via Vext GPIO36" --> OLED
        MCU --- UI
    end

    PWR --> HELTEC
    FEM --> ANT(("Antenna<br/>~2 dBi, max 28 dBm out"))
    MCU -- "release GPIO6<br/>pull-down on gate" --> DRV["MOSFET driver<br/>(receiver only)"]
    DRV --> ACT["Test LED on the bench"]
```

Receivers listen with the front-end LNA bypassed (about 5.8 mA instead of about 13 mA), which uses about 975 mAh a week. The 1500 mAh cell that fits the receiver box gives about 1.5 weeks against the 1 week target; light sleep between packets (see Next) should stretch that. Battery voltage goes back to the transmitter in every STATUS and FIRED reply, with a low-battery flag below 3.5 V.

## Custom boards

Three KiCad 10 projects: the **transmitter** in [`hardware/Scotch/`](hardware/Scotch/README.md), the **receiver** in [`hardware/ReceiverServo/`](hardware/ReceiverServo/README.md), and the older **solenoid receiver** in [`hardware/Receiver/`](hardware/Receiver/README.md), kept as the fallback. All are laid out and have JLCPCB order files; none has been ordered. The design notes and reasons for each part choice are in those READMEs. The diagram shows the transmitter and the servo receiver, with the parts only one board has labelled.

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

What it changes from the Heltec:

- **Radio:** E22-900M22S module on the same SPI pins as the Heltec, so `lib/link` carries over. The module switches its own TX path (DIO2 to TXEN); firmware drives RXEN on IO7.
- **Power:** a TPS63802 buck-boost holds 3.3 V down to a nearly flat cell, where an LDO would sag below about 3.6 V. A load-sharing power path lets the board run from USB with no battery fitted, for serial monitoring on the bench.
- **USB:** native USB on the ESP32-S3 handles flashing and the serial console, with BOOT (IO0) and RESET (EN) buttons. No USB-UART chip.
- **Indicators:** green and red LEDs on both units. Red only ever means "live" (armed or firing).
- **Transmitter screen:** a Good Display GDEM0154D67WT 1.54" e-paper panel, the −25 °C wide-temperature version, sharing SCK and MOSI with the radio. It holds its last screen with no power and is readable in sun; 0.3 s partial refresh is quick enough for the FIRE countdown.
- **Receivers** have no screen. They add a 5 V servo supply, which is off except for about 0.8 s during a release, and a magnetic sensor that sees whether the pin is home. The boost, the power switch and the servo pulses must all be right before the servo can move, and all three are off while the ESP32 starts.
- **Battery:** both use the same 1500 mAh 1S LiPo (803450, with its own protection board).

### Custom board pin map

ESP32-S3-WROOM-1 pins, checked against the datasheet v1.8, Table 3-1. Design notes for each pin are in the [transmitter](hardware/Scotch/README.md#pin-map) and [receiver](hardware/ReceiverServo/README.md#what-changed-from-the-solenoid-board) board READMEs.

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

The solenoid board uses these pins differently, see [its pin map](hardware/Receiver/README.md#pin-map-changes-from-the-transmitter).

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

The transmitter's build is `transmitter_board`. The servo receiver has none yet: `receiver_board` is for the solenoid board. Two rules to keep when changing the transmitter's:

- Read ARM and FIRE as plain inputs. The board has its own 10 k pull-ups, and the ESP32's pull-ups on those pins would switch on the release supply and its driver if the build ever ran on a receiver board.
- Never refresh the screen while the radio is sending or waiting for a reply, because the screen's boost converter is 4.8 mm from the radio.

## Firmware

### Layout

One PlatformIO project, shared libraries, one build per role. The arm/fire logic lives in `lib/logic` with no hardware code, so the native tests run it, including a simulated radio channel with dropped packets.

```mermaid
flowchart TB
    subgraph ENVS["PlatformIO environments (platformio.ini)"]
        BU["bringup<br/>src/bringup<br/>board check + ping-pong link test"]
        RM["remote, transmitter_board<br/>src/remote<br/>transmitter: switches, screen"]
        RX["receiver, receiver_board<br/>src/receiver<br/>receiver: release output"]
        NT["native<br/>test/<br/>unit + simulated-channel tests"]
    end
    subgraph LIBS["lib/"]
        BOARD["board<br/>pins, front-end modes,<br/>battery, Vext, LED, button"]
        LOGIC["logic<br/>receiver and transmitter<br/>state machines, countdown"]
        PROTO["proto<br/>packet format, HMAC tag,<br/>replay protection, airtime"]
        LINK["link<br/>radio setup, signed send,<br/>receive with RX-done time"]
    end
    EXT["RadioLib (SX1262)<br/>U8g2 (OLED)"]
    BU --> BOARD
    RM --> LOGIC
    RX --> LOGIC
    RM --> LINK
    RX --> LINK
    LOGIC --> PROTO
    LINK --> PROTO
    LINK --> BOARD
    LINK --> EXT
    BU --> EXT
    NT --> LOGIC
    NT --> PROTO
```

### Phone dashboard

The transmitter also advertises over Bluetooth LE as **SCOTCH Porterhouse**. `dashboard/index.html` is a Web Bluetooth page (Chrome on Android, Bluefy on iPhone) that shows every receiver's online status, battery, state and signal, from the transmitter's poll table. Status only: arming and firing stay on the switches. See `dashboard/README.md`.

### Toolchain

PlatformIO (VS Code extension or `pip install platformio`), Arduino framework, RadioLib for the SX1262, U8g2 for the OLED.

```sh
pio run -e receiver               # compile one build, flash nothing
pio run -e bringup -t upload      # build and flash the bring-up firmware
pio run -e receiver_board -t upload   # solenoid receiver board only, NOT the servo board
pio run -e transmitter_board -t upload   # build and flash the custom transmitter board
pio device monitor                # serial console, 115200 baud
pio test -e native                # unit tests on the laptop
```

`pio run` compiles the firmware into `.pio/build/` and, the first time, downloads the ESP32 compiler and libraries. It only touches a board if you add `-t upload`. With no `-e` it uses `bringup` alone, the default in `platformio.ini`, so always name the build you want. `remote`, `receiver`, `receiver_board` and `transmitter_board` also need `include/secrets.h`, see [Setting up a kit](#setting-up-a-kit).

If upload can't find the board, hold PRG, tap RST, release PRG to enter the bootloader, then upload again.

### Environments

| Env | What it is |
|---|---|
| `bringup` | Board check and link test. Same build on every board. |
| `remote` | The transmitter |
| `receiver` | A receiver on the curtain line (Heltec) |
| `receiver_servo_board` | A receiver on the custom board in `hardware/ReceiverServo`: a servo pulls the pin, no screen. Compiles, not yet run on hardware |
| `receiver_board` | A receiver on the **solenoid** board in `hardware/Receiver`, never the servo one: charges the 20 V solenoid supply on ARM, no screen. Compiles, not yet run on hardware |
| `transmitter_board` | The transmitter on the custom board in `hardware/Scotch`: e-paper screen, red and green lights. Compiles, not yet run on hardware |
| `native` | Unit tests on the laptop |

Every build checks which board it is on before it drives or pulls any pin (flash size, then the resistors on GPIO4 and GPIO6). On the wrong one it stops and prints `STOPPED: this firmware is for the ...`. This matters because GPIO4 and GPIO6 are switches on the transmitter but drive the release on the custom receiver boards. GPIO17 then tells the two receiver boards apart, so neither receiver build runs on the other's board.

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

**Board v0.2 only:** by calculation, a pin stuck about 6 mm out reads the same as home, because its magnet passes over the sensor on the way. v0.2.1 moves the sensor to fix that. On the first board, slide the pin slowly and type `pin` to check.

> **Never flash `receiver_board` on this board.** That build is for the older [solenoid board](hardware/Receiver/README.md#solenoid-supply-and-driver). It now stops if it finds itself on the wrong one, but builds from before 2026-12-24 don't: they would report "armed" and never release.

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

### Bring-up checklist (per Heltec board)

1. Flash `bringup`, open the monitor. LED blinks 3 times, OLED shows ID, battery and radio state.
2. `i` prints the board info. Front end should read `KCT8103L (V4.3)`.
3. `b` battery reading: compare with a multimeter on the battery plug and adjust `VBAT_DIVIDER` in `lib/board/src/pins.h` if it is off by more than ~50 mV.
4. With two boards powered, press PRG (or type `p`) on one. The other answers; both screens show RSSI/SNR each way.
5. `l` toggles the receive path between LNA and bypass. On the bench the RSSI should change by roughly 20 dB.

Bench output defaults to about 0 dBm at the antenna. `w <dBm>` changes it; the code caps it at 28 dBm (LIPD limit with the stock ~2 dBi antenna). Always have antennas fitted before transmitting.

### Setting up a kit

1. Generate the kit key once: `python3 tools/gen_secrets.py`. It writes `include/secrets.h` (gitignored). Every board in the kit must be flashed from the same file.
2. Flash `receiver` to each receiver, open the monitor and type `id 1`, `id 2`, ... (one ID per unit, stored in flash).
3. List the IDs (1 to 80, no gaps) in `RECEIVER_IDS` in `src/remote/main.cpp` and flash `remote` to the transmitter.
4. Wiring: transmitter ARM toggle between GPIO4 and GND, FIRE push button between GPIO6 and GND. Receiver release output GPIO6 drives the MOSFET gate, with a pull-down resistor (10 kOhm to GND) so it stays off during reset. For the bench the MOSFET drives an LED and resistor. On the custom boards all of this is on the board. Flash `transmitter_board` instead of `remote`; the servo receiver's build isn't written yet.

Console commands: transmitter `arm`, `disarm`, `fire`, `ping`, `t` (target), `w <dBm>`, `s`, `rot` (turn the e-paper image a quarter, custom board only); receiver `id <n>`, `s`.

### Pin notes (Heltec V4.3.1)

From Heltec's pinout and Meshtastic's `heltec_v4` variant:

- Front end KCT8103L: VFEM_Ctrl GPIO7 (rail), CSD GPIO2 (enable), CTX GPIO5 (receive: LOW = LNA, HIGH = bypass; must be HIGH to transmit). CPS is driven by SX1262 DIO2, so RadioLib's `setDio2AsRfSwitch(true)` handles TX/RX switching.
- SX1262: NSS 8, SCK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14, TCXO 1.8 V on DIO3.
- OLED: SDA 17, SCL 18, RST 21, powered by Vext (GPIO36, LOW = on).
- Battery: ADC_Ctrl GPIO37 HIGH, read GPIO1.
- LED GPIO35, PRG button GPIO0.
- Project I/O: GPIO4 (transmitter ARM switch) and GPIO6 (transmitter FIRE button, receiver release output). Both are plain ADC1 pins on the header, not strapping pins.

The custom boards keep the SX1262 pins, BATT on IO1 and GPIO6 (FIRE button on the transmitter, servo pulses on the receiver). GPIO4 is still ARM on the transmitter, but on the receiver board it switches on the servo supply. See the [custom board pin map](#custom-board-pin-map).

## Reference material

Datasheets for the custom board's parts and Dr Michael P. Hayes' ENCE461 *High-Speed Digital Design* lecture notes, which the PCB design cites throughout, are in [`hardware/Scotch/reference/`](hardware/Scotch/reference/README.md). Its README lists which part each file covers.

## Next

**Receiver, in this order**
1. Do the [hand test](https://claude.ai/artifact/HqqDaAU52un8mA2tb5PYcX), which has a shopping list and needs three printed parts (front, carrier and knob). It shows whether the eye slips off the pin at the low load of a real release, whether it comes out through a real, tight soft shackle, and whether the strop wraps round the webbing as the box turns over.
2. Repeat it with a real MG90S servo on a bench 5 V supply. It must stall under 0.8 A. Test it at the load the last box could hold, about 85 N on a 1 km line and 170 N on 2 km: by estimate a weak servo might stop at about 75 N.
3. Print the rest of the [box](mechanical/pull-pin/README.md#the-box) and check the fit.
4. Order the [board](hardware/ReceiverServo/README.md), once steps 1 and 2 have passed, and write [its firmware](hardware/ReceiverServo/README.md#what-the-firmware-has-to-do).
5. Load test every box to 1,000 N, and have a qualified person review the design before any use over people.

If the pin fails its tests, go back to the solenoid latch and fix its [open faults](mechanical/latch/README.md#known-faults) first.

**Transmitter**
- Order the board (v0.2 files only), and fit the first e-paper screen when it arrives.
- Print the [case](mechanical/transmitter/README.md) and check the fit.
- Flash `transmitter_board` on the first board. Check the screen is the right way up (`rot` turns it), then compare packet loss with and without a screen refresh.

**Firmware and radio**
- Bench test the arm/fire flow on three Heltec boards, including the synchronised release (needs a scope or logic analyser on two receiver outputs, which Cal doesn't have).
- Compare signal strength with the stub inside the printed receiver box and in free air.
- Raise the transmit power before any range test. Every build starts at 0 dBm, a bench setting, and a receiver has no command to change it.
- Range test mode on the transmitter, then a field test at 1 km and beyond.
- Light sleep on the receivers between packets, then measure listening current.
- Host the phone dashboard somewhere with https.
