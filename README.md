# Scotch-Release-System (SCOTCH)

SCOTCH drops a long highline off its curtain line by radio, so nobody has to roll out along the line to unclip it. This repo holds the firmware, the latch and housing models, the phone dashboard and the custom PCB.

**Names.** While the system is in development the two kinds of unit are called the **receiver** (hangs on the curtain line, holds the highline, fires the release) and the **transmitter** (the operator's handheld remote with ARM and FIRE). Their nicknames are **Scotch** (receiver) and **Porterhouse** (transmitter), because the scotch always beats the porterhouse. Some code and identifiers still use the nicknames or the older word "remote": the `remote` build environment and `src/remote/` are the transmitter, and the Bluetooth name is `SCOTCH Porterhouse`.

## The whole system

It has three parts:

1. **The rigging.** A 4 mm HMPE curtain line runs above the highline. Every 50 to 100 m a roller biner rides on it, and a spliced dogbone (about 400 mm) hangs from the biner down to a receiver box.
2. **The receivers** (the "magic box"). Each one hangs from its dogbone by the attachment point on top and holds the highline in a hook jaw underneath, round the fibre joint (soft shackles) that already links two highline sections. Inside: the electronics, a LiPo cell and a solenoid-tripped latch. The proof of concept has two, the real system 5 or more.
3. **The transmitter.** The operator holds a remote with an ARM switch and a FIRE button. It talks to every receiver over LoRa.

**Range.** The first lines are 200 m to 1 km, but lines of 1 km and more are expected (the highline world record is 4 km). The radio link is therefore designed for about **5 km**, the farthest a receiver could be from the transmitter.

### How a release goes

1. **Holding.** The latch is spring-loaded and held shut by a pawl, so a receiver holds the highline with no power. Receivers only listen; they never transmit on their own.
2. **Arm.** The operator flips ARM. The transmitter sends ARM to every receiver and waits until each one answers "armed" with its battery voltage. If any unit stays silent, FIRE is blocked.
3. **Fire.** The operator holds FIRE for 1 s within the 30 s arm window. The transmitter sends a countdown to a release instant about 3 s ahead and repeats it, so every unit fires at the same moment (within about 1 ms) even if it missed a packet.
4. **Release.** Each receiver pulses its solenoid, which trips the pawl. The line load swings the hook open and the highline falls clear. Only the highline's own fibre joint goes with it; nothing of the box is left on the highline. Each unit reports FIRED back.
5. **Retrieve.** The boxes stay on the curtain line. A stopper is fixed at the far end of that line, so hauling it in from the near end drags the stopper along, and it collects the boxes one by one until they all stack up at the near end.

### Design rules

- Fail-secure: losing power or a flat battery never drops the highline. Only a signed, armed FIRE does.
- Nothing metal stays on the highline, and the release must not damage either line (no burn wire). The latch is reset by hand after each release.
- Every command is signed with a per-kit key and carries a sequence number, so other kits, stray packets and replayed recordings are ignored.
- Radio link sized for about 5 km.
- Target of at least a week per charge on a receiver; every reply carries its battery voltage.
- Keep the receiver box as small as possible (currently about 74 × 44 × 50 mm).
- Enclosures are 3D printed in ASA or a similar high-temperature, high-impact filament (not metal, and not carbon-filled). A printed shell is cheap to reprint after an impact, and because it is RF-transparent the receivers can use internal antennas. The transmitter may get an external SMA antenna.

## Where things are up to

| Part | Status | Where |
|---|---|---|
| Firmware: radio protocol, arm/fire logic, both roles | Written and unit tested on the Heltec boards. Bench test of the full arm/fire flow still to do | This README (below), `lib/`, `src/`, `test/` |
| Phone dashboard | Working (Web Bluetooth, status only) | [`dashboard/`](dashboard/README.md) |
| Latch and receiver housing | Concept model, print-ready STLs, parts list | [`mechanical/latch/`](mechanical/latch/README.md), [`BOM.md`](mechanical/latch/BOM.md) |
| Custom PCB (ESP32-S3-WROOM-1 + E22-900M22S) | Schematic in progress (power, MCU, radio and USB done) | [`hardware/Scotch/`](hardware/Scotch/README.md), progress in [`STATUS.md`](hardware/Scotch/STATUS.md) |
| Original comms design | Approved 2026-12-09, notes added 2026-12-20 | [`docs/design/2026-12-09-comms-poc-design.md`](docs/design/2026-12-09-comms-poc-design.md) |
| Retrieval | Open. The stopper and haul-in above are the current plan; hauling could be by hand or a drill-driven reel | |

Development runs in two hardware stages:

1. **Proof of concept on Heltec WiFi LoRa 32 V4.3.1 boards** (one transmitter, two receivers). All the firmware in this repo targets these boards today.
2. **A custom board**, one design for both roles: an ESP32-S3-WROOM-1 with an Ebyte E22-900M22S LoRa module (SX1262), USB-C charging and a buck-boost 3.3 V supply. The transmitter adds a 1.54" e-paper screen; receivers have no screen. The LoRa pins match the Heltec's, so the radio code carries over. See [Custom board](#custom-board-in-progress).

## How the system works

### The big picture

One handheld **transmitter** talks over LoRa to the **receivers**. Each receiver hangs from the 4 mm curtain line on a dogbone and roller biner, and holds one attachment point of the highline. On command it fires its release so the webbing drops free; the receiver stays on the curtain line and nothing is left on the highline. The proof of concept is 1 transmitter and 2 receivers; the real system has 5 or more, up to about 5 km from the transmitter.

```mermaid
flowchart LR
    OP(["Operator"]) --> TX["Transmitter<br/>handheld remote<br/>screen, ARM switch, FIRE button"]
    TX <-. "LoRa 915-928 MHz<br/>signed commands + acks" .-> R1
    TX <-. " " .-> R2
    TX <-. " " .-> RN
    subgraph ROD["Curtain line (4 mm HMPE)"]
        direction LR
        R1["Receiver 1"] --- R2["Receiver 2"] --- RN["Receiver N<br/>(5 to 50 later)"]
    end
    R1 -- "holds / releases" --> HL[["Highline webbing"]]
    R2 -- "holds / releases" --> HL
    RN -- "holds / releases" --> HL
```

### Releasing: arm, then fire

The transmitter has two controls: an **ARM switch** and a **FIRE button**. The operator picks a target with PRG (ALL, or one receiver for testing and retries), flips ARM on, then holds FIRE for 1 s inside the 30 s arm window. FIRE is refused unless every targeted receiver confirmed armed.

All receivers release at the same instant. FIRE carries a countdown: the transmitter picks a release moment about 3 s ahead and repeats FIRE until then, each copy carrying the time left, so a receiver that missed the first copy still releases with the others (within about 1 ms). A receiver that hears no copy does not fire and shows as FAILED. Every command is signed with the kit key and carries a sequence number, so stray packets, other people's kit and replayed recordings are ignored.

```mermaid
sequenceDiagram
    actor Op as Operator
    participant TX as Transmitter
    participant R1 as Receiver 1
    participant R2 as Receiver 2
    Op->>TX: PRG: select target (ALL / R1 / R2 ...)
    Op->>TX: ARM switch on
    TX->>R1: ARM
    TX->>R2: ARM
    R1-->>TX: STATUS armed + battery mV (own time slot)
    R2-->>TX: STATUS armed + battery mV (own time slot)
    Note over TX: no answer: retry up to 5 times, then FAILED (fire stays blocked)
    Note over TX: every target armed, screen shows HOLD FIRE
    Op->>TX: hold FIRE button 1 s (within 30 s)
    Note over TX: release instant set 3 s ahead
    loop until just before the release instant
        TX->>R1: FIRE (id, ms left)
        TX->>R2: FIRE (id, ms left)
    end
    Note over R1,R2: both release at the same instant, output pulses 200 ms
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
    ARMED --> HOLDING: DISARM or 30 s window expires
    ARMED --> RELEASED: FIRE inside the window
    RELEASED --> HOLDING: RESET after the latch is re-set by hand
```

Receivers never transmit unprompted. The transmitter polls them (every 30 s while its screen is on) and shows each one's state, battery, signal strength and time since last heard.

### Radio link budget

At 915 MHz the free-space loss is about 92 dB at 1 km and about 106 dB at 5 km. The E22-900M22S puts out up to 22 dBm and the SX1262 hears about −129 dBm at SF9 / 125 kHz, so a 5 km line-of-sight link keeps roughly 40 dB of margin with small antennas, before terrain and body losses. The range test (see the comms design, section 9) will pick the final spreading factor. Australian LIPD rules cap output at 1 W EIRP (28 dBm conducted with a 2 dBi antenna).

## Proof-of-concept hardware (Heltec)

Every unit, transmitter and receiver, is the same Heltec WiFi LoRa 32 V4.3.1. The receiver adds a release driver on GPIO6: a MOSFET into a test LED for the bench, then the solenoid that trips the latch.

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
    DRV --> ACT["Test LED on the bench,<br/>latch solenoid in the box"]
```

Receivers listen with the front-end LNA bypassed (about 5.8 mA instead of about 13 mA), which uses about 975 mAh a week. The 1500 mAh cell that fits the receiver box gives about 1.5 weeks against the 1 week target; light sleep between packets (see Next) should stretch that. Battery voltage goes back to the transmitter in every STATUS and FIRED reply, with a low-battery flag below 3.5 V.

## Custom board (in progress)

One PCB design for both roles, in KiCad 10 under [`hardware/Scotch/`](hardware/Scotch/README.md). The design notes, full pin map and reasons for each part choice are in that folder's README.

```mermaid
flowchart LR
    USB["USB-C<br/>flash, serial, charge"] --> ESD["USBLC6-2SC6<br/>ESD"]
    ESD -- "VBUS" --> CHG["MCP73831<br/>LiPo charger ~450 mA"]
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
    MCU -- "receiver" --> REL["Solenoid driver IO6<br/>latch switch IO5"]
    MCU -- "transmitter" --> TXIO["ARM IO4, FIRE IO6<br/>1.54 in e-paper IO15-18"]
```

What it changes from the Heltec:

- **Radio:** E22-900M22S module on the same SPI pins as the Heltec, so `lib/link` carries over. The module switches its own TX path (DIO2 to TXEN); firmware drives RXEN on IO7.
- **Power:** a TPS63802 buck-boost holds 3.3 V down to a nearly flat cell, where an LDO would sag below about 3.6 V. A load-sharing power path lets the board run from USB with no battery fitted, for serial monitoring on the bench.
- **USB:** native USB on the ESP32-S3 handles flashing and the serial console, with BOOT (IO0) and RESET (EN) buttons. No USB-UART chip.
- **Indicators:** green and red LEDs on both units. Red only ever means "live" (armed or firing).
- **Transmitter screen:** a Good Display GDEM0154D67WT 1.54" e-paper panel, the −25 °C wide-temperature version, sharing SCK and MOSI with the radio. It holds its last screen with no power and is readable in sun; 0.3 s partial refresh is quick enough for the FIRE countdown.
- **Receivers** have no screen. They add the solenoid driver and the latch microswitch input.

### Custom board pin map

ESP32-S3-WROOM-1 pins, checked against the datasheet v1.8, Table 3-1. The same table, with design notes, is in [`hardware/Scotch/README.md`](hardware/Scotch/README.md#pin-map).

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
| Release | REL_DRV | IO6 | 6 | Solenoid MOSFET gate, pull-down |
| Release | LATCH_SW | IO5 | 5 | Latch microswitch, 1 k + clamp |

**Transmitter only**

| Block | Signal | GPIO | Module pin | Notes |
|---|---|---|---|---|
| Switches | ARM_SW | IO4 | 4 | Toggle to GND, 1 k + clamp |
| Switches | FIRE_SW | IO6 | 6 | Push button to GND, 1 k + clamp |
| E-paper display | EPD_CS | IO15 | 8 | 10 k pull-up |
| E-paper display | EPD_DC | IO16 | 9 | |
| E-paper display | EPD_RST | IO17 | 10 | |
| E-paper display | EPD_BUSY | IO18 | 11 | |
| E-paper display | EPD_SCLK / EPD_SDI | IO9 / IO10 | 17 / 18 | Shares the LoRa SCK and MOSI lines |

Avoid IO3, IO45, IO46 (strapping) and IO35 to IO37 (PSRAM on R8 modules). Spare: IO2, IO39 to IO42, IO43/IO44 (UART0, keep for debug), IO47/IO48.

The receiver board has its own build, `receiver_board`. The transmitter board still needs one (LEDs, e-paper, no KCT8103L front end). It must read ARM and FIRE as plain inputs, because the board has its own 10 k pull-ups.

## Firmware

### Layout

One PlatformIO project, shared libraries, one build per role. The arm/fire logic lives in `lib/logic` with no hardware code, so the native tests run it, including a simulated radio channel with dropped packets.

```mermaid
flowchart TB
    subgraph ENVS["PlatformIO environments (platformio.ini)"]
        BU["bringup<br/>src/bringup<br/>board check + ping-pong link test"]
        RM["remote<br/>src/remote<br/>transmitter: switches, screen"]
        RX["receiver<br/>src/receiver<br/>receiver: release output, screen"]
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
pio run -e bringup -t upload      # build and flash the bring-up firmware
pio device monitor                # serial console, 115200 baud
pio test -e native                # unit tests on the laptop
```

If upload can't find the board, hold PRG, tap RST, release PRG to enter the bootloader, then upload again.

### Environments

| Env | What it is |
|---|---|
| `bringup` | Board check and link test. Same build on every board. |
| `remote` | The transmitter |
| `receiver` | A receiver on the curtain line (Heltec) |
| `receiver_board` | A receiver on the custom board in `hardware/Receiver`: charges the 20 V solenoid supply on ARM, no screen. Not yet run on hardware |
| `native` | Unit tests on the laptop |

Every build checks which board it is on before it drives or pulls any pin (flash size, then the resistors on GPIO4 and GPIO6). On the wrong one it stops and prints `STOPPED: this firmware is for the ...`. This matters because GPIO4 and GPIO6 are switches on the transmitter but turn on the solenoid supply and the coil on the custom receiver board.

### Custom receiver board: how it arms

ARM turns the 20 V supply on. The receiver only answers "armed" once the capacitor reads 17.6 V, about half a second later, so the transmitter usually needs a second try before it shows ARMED. After that the supply pauses until the voltage sags to 18.2 V, which keeps it quiet for the radio most of the time. If it doesn't charge within 1 s, or goes above 23 V, the receiver disarms and the transmitter shows FAULT. FIRE is ignored unless the capacitor is charged. After a disarm the transmitter shows LIVE until the capacitor is below 1.5 V, about 26 s.

LEDs: red is on whenever the capacitor is live. Green blips every 5 s when holding, is steady when armed, flashes slowly when released, and flashes fast when the unit has no ID. `s` on the serial console prints the capacitor voltage and the latch switch.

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
3. List the IDs in `RECEIVER_IDS` in `src/remote/main.cpp` and flash `remote` to the transmitter.
4. Wiring: transmitter ARM toggle between GPIO4 and GND, FIRE push button between GPIO6 and GND. Receiver release output GPIO6 drives the MOSFET gate, with a pull-down resistor (10 kOhm to GND) so it stays off during reset. For the bench the MOSFET drives an LED and resistor.

Console commands: transmitter `arm`, `disarm`, `fire`, `ping`, `t` (target), `w <dBm>`, `s`; receiver `id <n>`, `s`.

### Pin notes (Heltec V4.3.1)

From Heltec's pinout and Meshtastic's `heltec_v4` variant:

- Front end KCT8103L: VFEM_Ctrl GPIO7 (rail), CSD GPIO2 (enable), CTX GPIO5 (receive: LOW = LNA, HIGH = bypass; must be HIGH to transmit). CPS is driven by SX1262 DIO2, so RadioLib's `setDio2AsRfSwitch(true)` handles TX/RX switching.
- SX1262: NSS 8, SCK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14, TCXO 1.8 V on DIO3.
- OLED: SDA 17, SCL 18, RST 21, powered by Vext (GPIO36, LOW = on).
- Battery: ADC_Ctrl GPIO37 HIGH, read GPIO1.
- LED GPIO35, PRG button GPIO0.
- Project I/O: GPIO4 (transmitter ARM switch) and GPIO6 (transmitter FIRE button, receiver release output). Both are plain ADC1 pins on the header, not strapping pins.

The custom board keeps the SX1262 pins, BATT on IO1 and the GPIO4/GPIO6 roles, but its other pins differ. See [`hardware/Scotch/README.md`](hardware/Scotch/README.md#pin-map).

## Reference material

Datasheets for the custom board's parts and Dr Michael P. Hayes' ENCE461 *High-Speed Digital Design* lecture notes, which the PCB design cites throughout, are in [`hardware/Scotch/reference/`](hardware/Scotch/reference/README.md). Its README lists which part each file covers.

## Next

- Bench test the arm/fire flow on three Heltec boards, including the synchronised release check (two receiver outputs on a scope or logic analyser).
- Light sleep on the receivers between packets, then measure listening current.
- Range test mode on the transmitter, then a field test at 1 km and beyond.
- Host the phone dashboard somewhere with https.
- Finish the custom board schematic (see [`STATUS.md`](hardware/Scotch/STATUS.md)), pick the solenoid supply, then lay out the board.
- Add a build for the custom transmitter board to the firmware (the receiver board has `receiver_board`).
