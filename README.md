<p align="center">
  <img src="assets/branding/logo.png" alt="Modest IoT CLI logo" width="240">
</p>

# Modest IoT CLI (`miot`)

[![Project status: roadmap](https://img.shields.io/badge/status-roadmap-blue.svg)](https://modest-iot.com/docs/ecosystem/roadmap)
[![Python: 3.12+](https://img.shields.io/badge/python-%3E%3D3.12-blue.svg)](pyproject.toml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE.md)

> **Status: early development.** The CLI is planned, but this repository does not yet contain an installable package or working `miot` command. The current `main.py` is an IDE starter sample.

Modest IoT CLI is the planned developer tool for starting and verifying projects in the Modest IoT ecosystem. It aims to turn a selection of framework edition, build integration, hardware board, and device components into a project structure that developers can understand, build, and extend, with IDE and simulator choices kept separate.

Modest IoT is built around thoughtful, local-first connected systems. Its projects are complementary layers—device firmware, developer tooling, and future edge and companion components—not replacements for the general-purpose tools developers already use.

## Project status

The CLI is a roadmap project and is not ready for installation or use. In particular, this repository currently has no command implementation, automated test suite, or supported release. Examples of future commands in design documents are illustrative, not executable.

The public Modest IoT website labels the `miot` CLI as Phase 1 roadmap work. Roadmap descriptions are plans, not availability or delivery guarantees.

## Planned capabilities

The product direction described in the Modest IoT ecosystem vision includes:

- Scaffolding Modest IoT projects for supported development workflows.
- Selecting a Nano Framework edition, build integration, and hardware board where supported, with optional IDE and simulator choices modeled separately.
- Using component metadata and templates to produce the source layout and build configuration required by the selected integration, plus optional verified simulator project files.
- Verifying project choices and surfacing configuration issues before a device build.
- Providing machine-readable `--json` output and an `agent sync` workflow for AI-assisted development.

These capabilities are design goals, not features available in this repository today. The CLI is intended to complement tools such as `arduino-cli`, `pio`, and `idf.py`, not to replace their build and device workflows.

### Planned command summary

The commands and parameters below summarize the planned interface. They are roadmap items, not executable commands; supported combinations must still be verified before implementation. See the [planned CLI and JSON contract](docs/cli-contract.md) for exact syntax, defaults, validation, exit codes, and payload schemas. The earlier `--platform` proposal bundled build integration, IDE, and simulator choices; the current model separates those dimensions.

| Command | Planned parameters | Planned capability |
|---|---|---|
| `miot init <name>` | Required `--edition`, `--build-integration`, and `--board`; repeatable `--sensor`, `--actuator`, and `--config`; optional `--connectivity`, `--ide`, `--simulator`, and `--json` | Generate an integration-specific project for a selected board and components. Recognized values are not necessarily supported combinations; see [Supported Combination Matrix](docs/compatibility-matrix.md). |
| `miot catalog` | `--json` for machine-readable output | List supported sensors, actuators, and connectivity drivers, with verified constraints such as pins, minimum sample period, bus type, and dependencies. |
| `miot agent sync` | Required `--scope`; optional `--destination` and `--json` | Copy or update matching, versioned assistant guidance while identifying its source and protecting user-authored files. This workflow is optional. |
| `miot doctor` | Optional `--project-root` and `--json` | Check relevant installed toolchains, project manifest validity, and declared compatibility with Ecosystem Train `2027.1`; report facts without installing tools or claiming to build or test hardware. |
| `miot docs` | `--json` to print the documentation URL without opening a browser | Open the canonical Modest IoT documentation in interactive use, with a useful fallback when a browser is unavailable. |

The compatibility matrix is the reference for proposed edition/build integration/board combinations. IDE and simulator choices are separate concerns, and component selections must also pass versioned metadata validation. The Nano Framework roadmap describes native ESP-IDF component support as in development; the corresponding `miot` integration is a future candidate, not released or verified support. The CLI contract defines the planned syntax and JSON schema; implementation and support verification remain pending.

## Intended technical direction

The planned stack targets Python 3.12 or newer, with Typer for the command-line interface, Jinja2 for generation templates, and JSON/YAML component metadata. Initial Python and runtime dependency constraints are declared in `pyproject.toml`; compatibility still needs validation as implementation proceeds.

## Installation and usage

There is no supported installation method or working command yet. Please do not treat a sample or roadmap command as an available interface. When an installable release is published, this section will include verified installation instructions and examples.

## Contributing

Documentation and product-design contributions are welcome while the CLI is being established. See [CONTRIBUTING.md](CONTRIBUTING.md) for the current contribution guidance, [docs/user-stories.md](docs/user-stories.md) for implementation-driving product requirements, [docs/adrs.md](docs/adrs.md) for architectural decisions, and [docs/class-diagram.puml](docs/class-diagram.puml) for the provisional DDD model.

## Related resources

- [Modest IoT official website](https://modest-iot.com/)
- [Modest IoT ecosystem roadmap](https://modest-iot.com/docs/ecosystem/roadmap)
- [Modest IoT Nano Framework](https://github.com/modest-iot/modest-iot-nano-framework)
- [Modest IoT organization on GitHub](https://github.com/modest-iot)

## License

This project is distributed under the Apache License, Version 2.0. See [LICENSE.md](LICENSE.md) for the license text.