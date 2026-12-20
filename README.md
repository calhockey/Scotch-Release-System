# Scotch-Release-System (SCOTCH)

SCOTCH: firmware for the curtain rod highline remote release proof of concept, on Heltec WiFi LoRa 32 V4.3.1 boards (one remote, two or more receivers).

The receivers are **Scotch** units and the remote is the **Porterhouse**, because the scotch always beats the porterhouse. Design: `2026-12-09-comms-poc-design.md` in the project files.

## The whole system

SCOTCH lets a highline rigger drop a long highline off its curtain line from a distance, without anyone rolling out along the line to unclip it. It has three parts:

1. **The rigging.** A 4 mm HMPE curtain line runs above the highline. Every 50 to 100 m a roller biner rides on it, and a spliced dogbone (about 400 mm) hangs from the biner down to a receiver box.
2. **The Scotch receivers** (the "magic box"). Each one hangs from its dogbone by the attachment point on top and holds the highline in a hook jaw underneath, round the fibre joint (soft shackles) that already links two highline sections. Inside: a Heltec WiFi LoRa 32 V4 board, a LiPo cell and a solenoid-tripped latch. The proof of concept has two, the real system 5 or more.
3. **The Porterhouse remote.** The operator, 200 to 1000 m away, holds a remote with an ARM switch and a FIRE button. It talks to every Scotch over LoRa.

### How a release goes

1. **Holding.** The latch is spring-loaded and held shut by a pawl, so a Scotch holds the highline with no power. Receivers only listen; they never transmit on their own.
2. **Arm.** The operator flips ARM. The Porterhouse sends ARM to every Scotch and waits until each one answers "armed" with its battery voltage. If any unit stays silent, FIRE is blocked.
3. **Fire.** The operator holds FIRE for 1 s within the 30 s arm window. The Porterhouse sends a countdown to a release instant about 3 s ahead and repeats it, so every unit fires at the same moment (within about 1 ms) even if it missed a packet.
4. **Release.** Each Scotch pulses its solenoid, which trips the pawl. The line load swings the hook open and the highline falls clear. Only the highline's own fibre joint goes with it; nothing of the box is left on the highline. Each unit reports FIRED back.
5. **Retrieve.** The boxes stay on the curtain line. A stopper is fixed at the far end of that line, so hauling it in from the near end drags the stopper along, and it collects the boxes one by one until they all stack up at the near end.

### Design rules

- Fail-secure: losing power or a flat battery never drops the highline. Only a signed, armed FIRE does.
- Nothing metal stays on the highline, and the release must not damage either line (no burn wire). The latch is reset by hand after each release.
- Every command is signed with a per-kit key and carries a sequence number, so other kits, stray packets and replayed recordings are ignored.
- Target of at least a week per charge on a receiver; every reply carries its battery voltage.
- Keep the box as small as possible (currently about 74 × 44 × 50 mm).

### Where each part lives

| Part | Where |
|---|---|
| Radio protocol, arm/fire logic, both firmwares | This README (below), `lib/`, `src/` |
| Latch, housing, parts list, STEP and STL files | [`mechanical/latch/`](mechanical/latch/README.md), [`BOM.md`](mechanical/latch/BOM.md) |

The retrieval scheme is still open. The stopper and haul-in described above are the current plan; hauling could be by hand or a drill-driven reel.

## How the system works

### The big picture

One handheld remote (the **Porterhouse**) talks over LoRa to the receivers (the **Scotch** units). Each receiver hangs from the 4 mm curtain line on a dogbone and roller biner, and holds one attachment point of the highline. On command it fires its release so the webbing drops free; the receiver stays on the curtain rod and nothing is left on the highline. The proof of concept is 1 remote and 2 receivers; the real system has 5 or more, 200 to 1000 m from the remote.

```mermaid
flowchart LR
    OP(["Operator"]) --> PH["Porterhouse<br/>handheld remote<br/>OLED, ARM switch, FIRE button"]
    PH <-. "LoRa 915-928 MHz<br/>signed commands + acks" .-> S1
    PH <-. " " .-> S2
    PH <-. " " .-> SN
    subgraph ROD["Curtain rod line (4 mm HMPE)"]
        direction LR
        S1["Scotch 1"] --- S2["Scotch 2"] --- SN["Scotch N<br/>(5 to 50 later)"]
    end
    S1 -- "holds / releases" --> HL[["Highline webbing"]]
    S2 -- "holds / releases" --> HL
    SN -- "holds / releases" --> HL
```

### Releasing: arm, then fire

The Porterhouse has two controls: an **ARM switch** and a **FIRE button**. The operator picks a target with PRG (ALL, or one receiver for testing and retries), flips ARM on, then holds FIRE for 1 s inside the 30 s arm window. FIRE is refused unless every targeted receiver confirmed armed.

All receivers release at the same instant. FIRE carries a countdown: the Porterhouse picks a release moment about 3 s ahead and repeats FIRE until then, each copy carrying the time left, so a Scotch that missed the first copy still releases with the others (within about 1 ms). A Scotch that hears no copy does not fire and shows as FAILED. Every command is signed with the kit key and carries a sequence number, so stray packets, other people's kit and replayed recordings are ignored.

```mermaid
sequenceDiagram
    actor Op as Operator
    participant PH as Porterhouse (remote)
    participant S1 as Scotch 1
    participant S2 as Scotch 2
    Op->>PH: PRG: select target (ALL / S1 / S2 ...)
    Op->>PH: ARM switch on
    PH->>S1: ARM
    PH->>S2: ARM
    S1-->>PH: STATUS armed + battery mV (own time slot)
    S2-->>PH: STATUS armed + battery mV (own time slot)
    Note over PH: no answer: retry up to 5 times, then FAILED (fire stays blocked)
    Note over PH: every target armed, screen shows HOLD FIRE
    Op->>PH: hold FIRE button 1 s (within 30 s)
    Note over PH: release instant set 3 s ahead
    loop until just before the release instant
        PH->>S1: FIRE (id, ms left)
        PH->>S2: FIRE (id, ms left)
    end
    Note over S1,S2: both release at the same instant, output pulses 200 ms
    S1-->>PH: FIRED + battery during pulse (own time slot)
    S2-->>PH: FIRED + battery during pulse (own time slot)
    Note over PH: missing FIRED: PING asks for state, then FIRED or FAILED
    Op->>PH: ARM switch off (disarms if not fired)
```

Each receiver only ever does one of three things:

```mermaid
stateDiagram-v2
    [*] --> HOLDING: power on (never fires on boot)
    HOLDING --> ARMED: ARM
    ARMED --> HOLDING: DISARM or 30 s window expires
    ARMED --> RELEASED: FIRE inside the window
    RELEASED --> HOLDING: RESET after the latch is re-set by hand
```

Receivers never transmit unprompted. The remote polls them (every 30 s while its screen is on) and shows each one's state, battery, signal strength and time since last heard.

### Hardware on each board

Every unit, remote and receiver, is the same Heltec WiFi LoRa 32 V4.3.1. The receiver adds a release driver on one GPIO: a MOSFET into a test LED for the proof of concept, and later the release actuator (most likely a solenoid; not locked in).

```mermaid
flowchart LR
    BAT["1S LiPo<br/>3000 mAh receiver<br/>1000 mAh+ remote"] --> PWR["Board power"]
    BAT -. "divider, ADC_Ctrl GPIO37<br/>read on GPIO1" .-> MCU

    subgraph HELTEC["Heltec WiFi LoRa 32 V4.3.1"]
        MCU["ESP32-S3R2<br/>16 MB flash, 2 MB PSRAM"]
        RADIO["SX1262 LoRa radio<br/>TCXO 1.8 V on DIO3"]
        FEM["KCT8103L front end<br/>PA + LNA"]
        OLED["0.96 in OLED<br/>SSD1315, I2C"]
        UI["PRG button GPIO0, LED GPIO35<br/>Porterhouse: ARM switch GPIO4, FIRE button GPIO6<br/>Scotch: release output GPIO6"]
        MCU -- "SPI: NSS 8, SCK 9, MOSI 10, MISO 11<br/>RST 12, BUSY 13, DIO1 14 IRQ" --> RADIO
        RADIO -- "RF + DIO2 to CPS (TX/RX switch)" --> FEM
        MCU -- "VFEM_Ctrl 7, CSD 2, CTX 5" --> FEM
        MCU -- "SDA 17, SCL 18, RST 21<br/>power via Vext GPIO36" --> OLED
        MCU --- UI
    end

    PWR --> HELTEC
    FEM --> ANT(("Antenna<br/>~2 dBi, max 28 dBm out"))
    MCU -- "release GPIO (TBD)<br/>pull-down on gate" --> DRV["MOSFET driver<br/>(receiver only)"]
    DRV --> ACT["Test LED now,<br/>release actuator later"]
```

Receivers listen with the front-end LNA bypassed (about 5.8 mA instead of about 13 mA), which gives roughly 3 weeks on a 3000 mAh cell against a 1 week target. Battery voltage goes back to the remote in every STATUS and FIRED reply, with a low-battery flag below 3.5 V.

### Firmware layout

One PlatformIO project, shared libraries, one build per role. The arm/fire logic lives in `lib/logic` with no hardware code, so the native tests run it, including a simulated radio channel with dropped packets.

```mermaid
flowchart TB
    subgraph ENVS["PlatformIO environments (platformio.ini)"]
        BU["bringup<br/>src/bringup<br/>board check + ping-pong link test"]
        RM["remote<br/>src/remote<br/>Porterhouse: switches, screen"]
        RX["receiver<br/>src/receiver<br/>Scotch: release output, screen"]
        NT["native<br/>test/<br/>unit + simulated-channel tests"]
    end
    subgraph LIBS["lib/"]
        BOARD["board<br/>pins, front-end modes,<br/>battery, Vext, LED, button"]
        LOGIC["logic<br/>Scotch and Porterhouse<br/>state machines, countdown"]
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

The Porterhouse also advertises over Bluetooth LE as **SCOTCH Porterhouse**. `dashboard/index.html` is a Web Bluetooth page (Chrome on Android, Bluefy on iPhone) that shows every Scotch unit's online status, battery, state and signal, from the remote's poll table. Status only: arming and firing stay on the switches. See `dashboard/README.md`.

## Toolchain

PlatformIO (VS Code extension or `pip install platformio`), Arduino framework, RadioLib for the SX1262, U8g2 for the OLED.

```sh
pio run -e bringup -t upload      # build and flash the bring-up firmware
pio device monitor                # serial console, 115200 baud
pio test -e native                # unit tests on the laptop
```

If upload can't find the board, hold PRG, tap RST, release PRG to enter the bootloader, then upload again.

## Environments

| Env | What it is |
|---|---|
| `bringup` | Board check and link test. Same build on every board. |
| `remote` | Porterhouse, the handheld remote |
| `receiver` | Scotch, the release receiver on the curtain rod |
| `native` | Unit tests on the laptop |

## Bring-up checklist (per board)

1. Flash `bringup`, open the monitor. LED blinks 3 times, OLED shows ID, battery and radio state.
2. `i` prints the board info. Front end should read `KCT8103L (V4.3)`.
3. `b` battery reading: compare with a multimeter on the battery plug and adjust `VBAT_DIVIDER` in `lib/board/src/pins.h` if it is off by more than ~50 mV.
4. With two boards powered, press PRG (or type `p`) on one. The other answers; both screens show RSSI/SNR each way.
5. `l` toggles the receive path between LNA and bypass. On the bench the RSSI should change by roughly 20 dB.

Bench output defaults to about 0 dBm at the antenna. `w <dBm>` changes it; the code caps it at 28 dBm (LIPD limit with the stock ~2 dBi antenna). Always have antennas fitted before transmitting.

## Setting up a kit

1. Generate the kit key once: `python3 tools/gen_secrets.py`. It writes `include/secrets.h` (gitignored). Every board in the kit must be flashed from the same file.
2. Flash `receiver` to each Scotch, open the monitor and type `id 1`, `id 2`, ... (one ID per unit, stored in flash).
3. List the IDs in `RECEIVER_IDS` in `src/remote/main.cpp` and flash `remote` to the Porterhouse.
4. Wiring: Porterhouse ARM toggle between GPIO4 and GND, FIRE push button between GPIO6 and GND. Scotch release output GPIO6 drives the MOSFET gate, with a pull-down resistor (10 kOhm to GND) so it stays off during reset. For the proof of concept the MOSFET drives an LED and resistor.

Console commands: Porterhouse `arm`, `disarm`, `fire`, `ping`, `t` (target), `w <dBm>`, `s`; Scotch `id <n>`, `s`.

## Pin notes (V4.3.1)

From Heltec's pinout and Meshtastic's `heltec_v4` variant:

- Front end KCT8103L: VFEM_Ctrl GPIO7 (rail), CSD GPIO2 (enable), CTX GPIO5 (receive: LOW = LNA, HIGH = bypass; must be HIGH to transmit). CPS is driven by SX1262 DIO2, so RadioLib's `setDio2AsRfSwitch(true)` handles TX/RX switching.
- SX1262: NSS 8, SCK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14, TCXO 1.8 V on DIO3.
- OLED: SDA 17, SCL 18, RST 21, powered by Vext (GPIO36, LOW = on).
- Battery: ADC_Ctrl GPIO37 HIGH, read GPIO1.
- LED GPIO35, PRG button GPIO0.
- Project I/O: GPIO4 (Porterhouse ARM switch) and GPIO6 (Porterhouse FIRE button, Scotch release output). Both are plain ADC1 pins on the header, not strapping pins.

## Next

- Bench test the arm/fire flow on three boards, including the synchronised release check (two Scotch outputs on a scope or logic analyser).
- Light sleep on the Scotch units between packets, then measure listening current.
- Range test mode on the Porterhouse.
- Host the phone dashboard somewhere with https.
