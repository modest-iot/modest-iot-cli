# Supported Combination Matrix

> **Status:** This is the proposed Phase 1 compatibility baseline for `miot`, not a claim that the CLI or project generation is implemented. No generated project has yet been validated by this repository.

## Baseline and terms

The framework reference for this matrix is Modest IoT Nano Framework `v2.1.0`. Its published project describes the current C++ edition as an Arduino library for ESP32 and lists Arduino Library Manager and PlatformIO Registry distribution. Its `v2.1.0` release notes document selected Wokwi scenarios, not general hardware or simulator qualification. These upstream facts establish a candidate baseline only; `miot` must validate generated output before claiming CLI support.

The earlier `--platform` proposal grouped unrelated values. The proposed contract separates build integration (`arduino-cli`, `platformio`), hardware board, IDE (`arduino-ide`, `clion`), and simulator (`wokwi`). The compatibility selection is framework edition plus build integration plus board; an IDE or simulator is an optional layer that cannot make an otherwise unsupported selection valid. Versioned `BoardProfile` metadata maps a canonical board identifier to the selected integration's target identifier (such as an Arduino FQBN or PlatformIO board ID) and, when Wokwi is selected, to its simulator board identifier.

## Edition and build integration matrix

| Framework edition | Build integration | Phase 1 decision | Basis and boundary |
|---|---|---|---|
| `arduino` | `arduino-cli` | Framework candidate; not yet `miot`-supported | Framework `v2.1.0` is an Arduino library. The CLI-specific sketch layout, board selection, and generated project still require validation. |
| `arduino` | `platformio` | Framework candidate; not yet `miot`-supported | Framework `v2.1.0` is published through the PlatformIO Registry. The `miot` manifest, build configuration, and generated project still require validation. |
| `arduino` | `cmake` | Not supported in Phase 1 | A native CMake project is a distinct build integration; CLion's ability to open CMake projects does not establish framework or generated-project compatibility. |
| `esp-idf` | Any | Unsupported | Framework `v2.1.0` documents its C++ Arduino edition; the reviewed release does not establish a native ESP-IDF edition. PlatformIO's ability to use ESP-IDF does not establish that this framework supports it. |

The Arduino CLI and PlatformIO rows are candidates based on upstream Arduino-library/distribution evidence only; `miot` does not currently accept or generate them. Before either is marked supported by `miot`, generated output must be validated against the declared framework release, selected board, and integration's documented build process.

## IDE, simulator, and component constraints

- Arduino IDE is an IDE choice, not a build integration. An Arduino sketch is a folder with a primary `.ino` whose name matches the folder; Arduino CLI optionally supports `sketch.yaml` project build profiles. Support for generating that profile depends on the selected CLI version and verified metadata. Selecting Arduino IDE does not establish that the generated sketch or `arduino-cli` workflow is supported by `miot`.
- CLion is an IDE choice. Its PlatformIO integration opens a PlatformIO project using `platformio.ini`; any plugin-managed CMake support files are not a separate native CMake build mode for `miot`. A native CMake route requires an explicitly supported compatibility entry and generated `CMakeLists.txt`; the current CMake row is rejected in Phase 1. `CMakeFiles/` is generated build-tree state, not scaffold input or a source artifact.
- Wokwi is an optional simulation overlay, not a standalone edition or build integration. For a verified scenario, `wokwi.toml` references expected firmware and optional debug-symbol outputs from the selected build integration, while `diagram.json` describes the simulated board and circuit. They are separate files; Wokwi does not compile the firmware. Do not infer general Wokwi coverage from the examples that have scenarios.
- A board selection must be valid for the framework edition and build integration. Wokwi eligibility also requires a verified mapping from that board and selected components to a simulator scenario.
- A sensor, actuator, or connectivity selection is eligible only when its catalog metadata identifies the framework release, required dependencies/configuration, and applicable edition/build integration. A valid edition/build pair does not make every component or component combination valid.
- Accept a full `miot init` request only when its edition, build integration, board, selected components, dependencies, and declared resource constraints all pass the versioned compatibility metadata. Reject unsupported and unverified combinations before writing project files.
- Keep metadata-based compatibility distinct from compilation, simulation, physical-device behavior, and electrical safety. A check at one level is not evidence for the others.

## Implementation gate

The initial implementation may target the `arduino-cli` and PlatformIO integrations marked as candidates above. The matrix must move a row to “supported by `miot`” only after the generated project has reproducible validation for that exact framework release, board, and integration, and the support evidence is recorded. Do not expose native CMake or ESP-IDF as supported integrations in Phase 1, or CLion and Wokwi as build integrations.

## Evidence

- [Modest IoT Nano Framework `v2.1.0` README](https://github.com/modest-iot/modest-iot-nano-framework/blob/v2.1.0/README.md)
- [Modest IoT Nano Framework `v2.1.0` release notes](https://github.com/modest-iot/modest-iot-nano-framework/releases/tag/v2.1.0)
- [Arduino CLI sketch specification](https://docs.arduino.cc/arduino-cli/sketch-specification)
- [Arduino CLI sketch project file and build profiles](https://docs.arduino.cc/arduino-cli/sketch-project-file)
- [CLion PlatformIO integration](https://www.jetbrains.com/help/clion/platformio.html)
- [CLion CMake projects](https://www.jetbrains.com/help/clion/quick-cmake-tutorial.html)
- [Wokwi project configuration](https://docs.wokwi.com/vscode/project-config)
- [Wokwi PlatformIO projects](https://docs.wokwi.com/vscode/platformio)