# Supported Combination Matrix

> **Status:** This is the Phase 1 compatibility baseline for `miot`. One exact selection is supported by generated-output review and Arduino CLI compilation: Arduino `v2.1.0`, `arduino-cli`, DOIT ESP32 DEVKIT V1, and `actuator.status_indicator_led`. This narrow evidence does not generalize to other selections or claim physical-device qualification.

## Baseline and terms

The released framework reference for this matrix is Modest IoT Nano Framework `v2.1.0`. Its published project describes the current C++ edition as an Arduino library for ESP32 and lists Arduino Library Manager and PlatformIO Registry distribution. The upstream improvement roadmap now describes preparation for native ESP-IDF component support; that work is in development and is not evidence that a released framework version or a `miot`-generated project supports it. The `v2.1.0` release notes document selected Wokwi scenarios, not general hardware or simulator qualification. These upstream facts establish candidate baselines only; `miot` must validate generated output before claiming CLI support.

The earlier `--platform` proposal grouped unrelated values. The proposed contract separates build integration (`arduino-cli`, `platformio`, and the developing native `esp-idf` integration), hardware board, IDE (`arduino-ide`, `clion`), and simulator (`wokwi`). Native ESP-IDF is a distinct build integration, not a synonym for generic CMake: it uses the ESP-IDF project/build workflow even though that workflow is CMake-based. Registering the framework as an ESP-IDF component is upstream packaging work, not a `miot` build-integration or support claim by itself. The compatibility selection is framework edition plus build integration plus board; an IDE or simulator is an optional layer that cannot make an otherwise unsupported selection valid. Versioned `BoardProfile` metadata maps a canonical board identifier to the selected integration's target identifier (such as an Arduino FQBN, PlatformIO board ID, or ESP-IDF target) and, when Wokwi is selected, to its simulator board identifier.

## Edition and build integration matrix

| Framework edition | Build integration | Phase 1 decision | Basis and boundary |
|---|---|---|---|
| `arduino` | `arduino-cli` | Supported only for the exact status-indicator selection below | Generated sketch validated with Arduino CLI `1.6.1`, Espressif core `4.0.0`, and framework `v2.1.0`; this does not establish general Arduino CLI target coverage. |
| `arduino` | `platformio` | Framework candidate; not yet `miot`-supported | Framework `v2.1.0` is published through the PlatformIO Registry. The `miot` manifest, build configuration, and generated project still require validation. |
| `arduino` | `cmake` | Not supported in Phase 1 | A native CMake project is a distinct build integration; CLion's ability to open CMake projects does not establish framework or generated-project compatibility. |
| `esp-idf` | `esp-idf` | Upstream integration in development; not yet `miot`-supported | The upstream roadmap describes preparation for native ESP-IDF component support. No released framework version or generated `miot` project has been validated for this integration. |
| `esp-idf` | `arduino-cli` or `platformio` | Not established; not supported by this matrix | These rows describe Arduino build workflows; native ESP-IDF component registration does not establish compatibility with either one. |
| `esp-idf` | `cmake` | Not supported as a separate integration | Use the distinct `esp-idf` integration for the ESP-IDF-managed CMake workflow; generic CMake support is not implied. |

PlatformIO remains a candidate based on upstream distribution evidence; no `miot`-generated PlatformIO project is supported. Arduino CLI support is limited to the exact selection below; other Arduino CLI combinations remain unverified and are rejected. Native ESP-IDF is an upstream in-development candidate, not an available or validated `miot` target. Any additional support requires generated-output review and reproducible validation for the exact framework release, board, integration, and components.

### Exact supported selection

| Framework release | Edition | Build integration | Board | Components | Validated build environment |
|---|---|---|---|---|---|
| `v2.1.0` | `arduino` | `arduino-cli` | DOIT ESP32 DEVKIT V1 (`esp32:esp32:esp32doit-devkit-v1`) | `actuator.status_indicator_led` | Arduino CLI `1.6.1`, Espressif Arduino core `4.0.0` |

The component is the upstream status-indicator example's external LED actuator on GPIO 27. The reviewed generated files and build evidence are documented in [the exact compatibility evidence](compatibility-evidence/arduino-cli-esp32-devkit-v1-v2.1.0.md). No simulator or IDE integration is included in this support row.

## IDE, simulator, and component constraints

- Arduino IDE is an IDE choice, not a build integration. An Arduino sketch is a folder with a primary `.ino` whose name matches the folder; Arduino CLI optionally supports `sketch.yaml` project build profiles. Support for generating that profile depends on the selected CLI version and verified metadata. The exact support row above is validated for Arduino CLI only; it is not evidence for an Arduino IDE workflow.
- CLion is an IDE choice. Its PlatformIO integration opens a PlatformIO project using `platformio.ini`; any plugin-managed CMake support files are not a separate native CMake build mode for `miot`. A native CMake route requires an explicitly supported compatibility entry and generated `CMakeLists.txt`; the current generic CMake row is rejected in Phase 1. ESP-IDF also uses CMake internally, but its project/component conventions belong to the separate `esp-idf` integration. `CMakeFiles/` is generated build-tree state, not scaffold input or a source artifact.
- Wokwi is an optional simulation overlay, not a standalone edition or build integration. For a verified scenario, `wokwi.toml` references expected firmware and optional debug-symbol outputs from the selected build integration, while `diagram.json` describes the simulated board and circuit. They are separate files; Wokwi does not compile the firmware. Do not infer general Wokwi coverage from the examples that have scenarios.
- A board selection must be valid for the framework edition and build integration. Wokwi eligibility also requires a verified mapping from that board and selected components to a simulator scenario.
- A sensor, actuator, or connectivity selection is eligible only when its catalog metadata identifies the framework release, required dependencies/configuration, and applicable edition/build integration. A valid edition/build pair does not make every component or component combination valid.
- Accept a full `miot init` request only when its edition, build integration, board, selected components, dependencies, and declared resource constraints all pass the versioned compatibility metadata. Reject unsupported and unverified combinations before writing project files.
- Keep metadata-based compatibility distinct from compilation, simulation, physical-device behavior, and electrical safety. A check at one level is not evidence for the others.

## Implementation gate

The current `miot` baseline supports only the exact Arduino CLI status-indicator selection above. PlatformIO and native ESP-IDF remain candidates; native ESP-IDF can be evaluated as upstream component support develops. Any expansion requires reproducible generated-project validation and recorded evidence for the exact release, board, integration, and components. Do not expose generic native CMake as supported in Phase 1, or CLion and Wokwi as build integrations.

## Evidence

- [Modest IoT Nano Framework `v2.1.0` README](https://github.com/modest-iot/modest-iot-nano-framework/blob/v2.1.0/README.md)
- [Exact Arduino CLI status-indicator generated-output and build evidence](compatibility-evidence/arduino-cli-esp32-devkit-v1-v2.1.0.md)
- [Modest IoT Nano Framework `v2.1.0` release notes](https://github.com/modest-iot/modest-iot-nano-framework/releases/tag/v2.1.0)
- [Modest IoT Nano Framework improvement roadmap](https://github.com/modest-iot/modest-iot-nano-framework/blob/main/docs/improvements.md) — describes preparation for native ESP-IDF component support; roadmap evidence only, not a released support claim.
- [Arduino CLI sketch specification](https://docs.arduino.cc/arduino-cli/sketch-specification)
- [Arduino CLI sketch project file and build profiles](https://docs.arduino.cc/arduino-cli/sketch-project-file)
- [CLion PlatformIO integration](https://www.jetbrains.com/help/clion/platformio.html)
- [CLion CMake projects](https://www.jetbrains.com/help/clion/quick-cmake-tutorial.html)
- [Wokwi project configuration](https://docs.wokwi.com/vscode/project-config)
- [Wokwi PlatformIO projects](https://docs.wokwi.com/vscode/platformio)