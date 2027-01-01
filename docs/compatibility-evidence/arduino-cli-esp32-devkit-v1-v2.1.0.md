# Arduino CLI status-indicator compatibility evidence

## Exact selection

| Dimension | Verified value |
|---|---|
| Framework release | Modest IoT Nano Framework `v2.1.0` |
| Edition | `arduino` |
| Build integration | `arduino-cli` |
| Board | DOIT ESP32 DEVKIT V1 (`esp32:esp32:esp32doit-devkit-v1`) |
| Selected component | `actuator.status_indicator_led` |
| Optional IDE / simulator | None |

The selected component is the external status LED actuator from the upstream
`StatusIndicator` example. Its fixed GPIO 27 pin and 500 ms interval follow that
release's example; this evidence does not generalize to other components,
boards, integrations, simulator scenarios, or framework releases.

## Generated-output review

The reviewable output snapshot is
[`tests/fixtures/generated/arduino_cli_esp32_devkit_v1_status_indicator/`](../../tests/fixtures/generated/arduino_cli_esp32_devkit_v1_status_indicator/).
The positive CLI test generates the exact selection and compares every
generated file, including its canonical trailing newline, with this snapshot.
The `.ino` uses the documented `Device`,
`Event`, `Led`, timer scheduler, and asynchronous engine APIs; the Arduino CLI
sketch filename matches the project directory name, and `miot-project.json`
records the resolved framework release and selected target.

## Source and build validation

- Framework API and example: [Modest IoT Nano Framework `v2.1.0` status-indicator example](https://github.com/modest-iot/modest-iot-nano-framework/blob/v2.1.0/examples/StatusIndicator/StatusIndicator.ino).
- Framework library manifest: [`v2.1.0` library metadata](https://github.com/modest-iot/modest-iot-nano-framework/blob/v2.1.0/library.properties).
- Board target: Espressif Arduino-ESP32 core `4.0.0`; local `arduino-cli board listall` resolves the named board to `esp32:esp32:esp32doit-devkit-v1`.
- Build command: `arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1 .` from the generated project, with Arduino CLI `1.6.1`, the Espressif core `4.0.0`, and the framework library `2.1.0` installed.
- Build outcome: passed. The compiler reported 1,093,392 bytes of program storage (83% of 1,310,720 bytes) and 50,668 bytes of global memory (15% of 327,680 bytes).

This is generated-output and compilation evidence only. No physical board was
qualified; `miot` does not replace Arduino CLI or guarantee hardware behavior.