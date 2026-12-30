# Modest IoT CLI (`miot`)

> **Status: early development.** The CLI is planned, but this repository does not yet contain an installable package or working `miot` command. The current `main.py` is an IDE starter sample.

Modest IoT CLI is the planned developer tool for starting and verifying projects in the Modest IoT ecosystem. It aims to turn a selection of framework edition, development platform, and device components into a project structure that developers can understand, build, and extend.

Modest IoT is built around thoughtful, local-first connected systems. Its projects are complementary layers—device firmware, developer tooling, and future edge and companion components—not replacements for the general-purpose tools developers already use.

## Project status

The CLI is a roadmap project and is not ready for installation or use. In particular, this repository currently has no package/dependency manifest, command implementation, automated test suite, or supported release. Examples of future commands in design documents are illustrative, not executable.

The public Modest IoT website labels the `miot` CLI as Phase 1 roadmap work. Roadmap descriptions are plans, not availability or delivery guarantees.

## Planned capabilities

The product direction described in the Modest IoT ecosystem vision includes:

- Scaffolding Modest IoT projects for supported development workflows.
- Selecting a Nano Framework edition and target platform where supported by the generated project.
- Using component metadata and templates to produce consistent project code and configuration.
- Verifying project choices and surfacing configuration issues before a device build.
- Providing machine-readable `--json` output and an `agent sync` workflow for AI-assisted development.

These capabilities are design goals, not features available in this repository today. The CLI is intended to complement tools such as `arduino-cli`, `pio`, and `idf.py`, not to replace their build and device workflows.

## Intended technical direction

The current ecosystem vision proposes Python 3.11 or newer, Typer for the command-line interface, Jinja2 for generation templates, and JSON/YAML component metadata. These choices describe the intended design; implementation and supported versions have not yet been established in this repository.

## Installation and usage

There is no supported installation method or working command yet. Please do not treat a sample or roadmap command as an available interface. When an installable release is published, this section will include verified installation instructions and examples.

## Contributing

Documentation and product-design contributions are welcome while the CLI is being established. See [CONTRIBUTING.md](CONTRIBUTING.md) for the current contribution guidance, [docs/user-stories.md](docs/user-stories.md) for proposed user needs, and [docs/adrs.md](docs/adrs.md) for the architectural direction.

## Related resources

- [Modest IoT official website](https://modest-iot.com/)
- [Modest IoT ecosystem roadmap](https://modest-iot.com/docs/ecosystem/roadmap)
- [Modest IoT Nano Framework](https://github.com/modest-iot/modest-iot-nano-framework)
- [Modest IoT organization on GitHub](https://github.com/modest-iot)

## License

This project is distributed under the Apache License, Version 2.0. See [LICENSE.md](LICENSE.md) for the license text.