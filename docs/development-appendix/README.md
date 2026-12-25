# Development appendix

Everything here is **not in the current build**: earlier designs, the first prototype, and the change logs. The current build is in the [main README](../../README.md). Don't make, order or flash anything from here without checking there first. Numbers and links are as they were when each design was set aside.

## Earlier designs

| Design | Why it isn't in the build | Files |
|---|---|---|
| [Three-ring release](three-ring-release.md) | Replaced by the pull-out pin on 2026-12-23. The highline holds itself up at the release, so there is no heavy load for the rings to let go of | [`mechanical/three-ring/`](../../mechanical/three-ring) |
| [Solenoid latch and its box](solenoid-latch.md), [parts list](solenoid-latch-parts.md), [history](solenoid-latch-history.md) | The fallback if the pull-out pin fails its tests. It has [open faults](solenoid-latch.md#known-faults) | [`mechanical/latch/`](../../mechanical/latch) |
| [Solenoid receiver board](solenoid-receiver-board.md), [review](solenoid-receiver-board-review-2026-12-22.pdf) | Goes with the solenoid latch. Its firmware build is `receiver_board` | [`hardware/Receiver/`](../../hardware/Receiver), [layout scripts](../../hardware/tools/receiver-layout/README.md) |
| [Tape-loop latch](solenoid-latch-history.md#the-tape-loop-version-before-2026-12-13) | Replaced by the hook latch before 2026-12-13 | |

## Prototype and first design

| Document | What it is |
|---|---|
| [Heltec prototype](heltec-prototype.md) | The development boards the firmware was first written for. Still used for bench tests |
| [Comms design, 2026-12-09](comms-poc-design.md) | The original radio and arm/fire design, with a list of what has changed since. Its [test plan](comms-poc-design.md#9-test-plan) still applies |

## Change logs

| Log | Covers |
|---|---|
| [Transmitter board](transmitter-board-log.md) | Every schematic and layout change up to v0.3 |
| [Other current parts](changes-to-current-parts.md) | Receiver board changes, version by version, and the transmitter case |
