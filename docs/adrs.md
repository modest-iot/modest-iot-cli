# Architecture Decision Records

This document records the intended architectural direction for Modest IoT CLI (`miot`). Because the repository is still an early scaffold, the records below capture product decisions from the Modest IoT ecosystem vision; they do not imply that the architecture has been implemented or validated in code.

## Index

| ID | Decision | Status |
|---|---|---|
| ADR-001 | Keep the CLI focused on Modest IoT scaffolding and verification | Accepted direction; implementation pending |
| ADR-002 | Use Python, Typer, and Jinja2 as the planned technology stack | Accepted direction; implementation pending |
| ADR-003 | Drive generation from component metadata and templates | Accepted direction; implementation pending |
| ADR-004 | Treat machine-readable output and agent synchronization as explicit contracts | Accepted direction; implementation pending |
| ADR-005 | Use Domain-Driven Design to shape the domain model and boundaries | Accepted direction; implementation pending |
| ADR-006 | Gate project support on a versioned compatibility matrix | Accepted direction; implementation pending |

## ADR-001: Keep the CLI focused on Modest IoT scaffolding and verification

- **Date:** 2026-12-30
- **Status:** Accepted product direction; implementation pending

### Context

Developers need help translating Modest IoT component and platform choices into a coherent project. General-purpose tools already own compilation, upload, and debugging workflows for their respective platforms.

### Decision

Build `miot` as a standalone Modest IoT developer tool for project scaffolding and verification. It should complement tools such as `arduino-cli`, `pio`, and `idf.py`, not replace them or claim to perform their jobs.

### Consequences

- CLI features should be evaluated by whether they improve Modest IoT project setup or verification.
- Build, upload, and platform-specific operations should be delegated to the appropriate ecosystem tools when needed.
- Product and documentation must distinguish scaffold validation from compilation and physical-device qualification.

## ADR-002: Use Python, Typer, and Jinja2 as the planned technology stack

- **Date:** 2026-12-30
- **Status:** Accepted product direction; implementation pending

### Context

The CLI needs a cross-platform command-line interface, a maintainable way to generate project files, and a technology direction compatible with the broader Modest IoT Python tooling.

### Decision

The planned stack targets Python 3.12 or newer, with Typer for the command-line interface and Jinja2 for project templates. JSON or YAML files are the proposed format for component metadata. Initial Python and runtime dependency constraints are declared in `pyproject.toml` and remain subject to validation during implementation.

### Consequences

- A future package should declare and test its supported Python and dependency versions.
- Templates and metadata should be reviewed as product inputs, with validation for malformed or incompatible values.
- This decision does not mean the repository currently has a working Typer application.

## ADR-003: Drive generation from component metadata and templates

- **Date:** 2026-12-30
- **Status:** Accepted product direction; implementation pending

### Context

Generated projects need to reflect selected sensors, actuators, connectivity, framework edition, build integration, and hardware board. IDE and simulator preferences add optional concerns without replacing the build integration. Duplicating these rules across command handlers would make changes difficult to review and keep consistent.

### Decision

Use explicit component metadata together with templates as the planned basis for generating project files. A generation plan selects file specifications from the typed project selection; rendering turns those specifications into file content, and the filesystem writer handles only rendered files. The selected build integration determines the source layout and build manifest. An Arduino sketch is a folder with a matching primary `.ino`; Arduino CLI also supports an optional `sketch.yaml` project file with build profiles. A PlatformIO project uses `platformio.ini` and a separate C++ entry point. Build settings belong in the integration's manifest unless that integration requires a separate profile file; generation must not duplicate them. Resolve a stable `BoardTarget` through versioned `BoardProfile` metadata that maps it to integration-specific target IDs and an optional Wokwi board ID, rather than embedding tool-specific IDs in command parsing or templates. CLion's PlatformIO integration can consume a PlatformIO project without requiring `miot` to generate IDE-owned state. A native CMake project is a separate build integration, with `CMakeLists.txt` as its manifest; it is a future candidate, not a Phase 1 target. `CMakeFiles/` is generated build state, not scaffold input. A Wokwi overlay consists of separate run configuration and circuit diagram files; the run configuration references expected build outputs, while the diagram describes the simulated board and circuit. These overlays do not compile firmware or redefine its build integration. The CLI should consume the framework’s public interfaces and metadata; it should not modify the Nano Framework itself as a side effect of project generation.

### Consequences

- The metadata schema, template boundaries, validation rules, and compatibility model must be defined before the generator is considered stable.
- Generated names, source layouts, manifests, and simulator paths should be traceable to declared metadata rather than hidden assumptions.
- Wokwi run configuration and circuit diagram files are emitted only for an explicitly selected, verified board/component scenario; paths must match the selected integration's documented build outputs.
- Generate Arduino CLI `sketch.yaml` profiles only when the supported CLI version and project requirements call for them; otherwise use the selected workflow's manifest or documented build invocation without emitting duplicate configuration.
- Avoid generating IDE-specific or machine-local project state by default. If native CMake is later supported, its build files belong to that build integration, not to CLion metadata.
- Catalog support must not be claimed until component names, APIs, and platform compatibility have been checked against the relevant framework release.

## ADR-004: Treat machine-readable output and agent synchronization as explicit contracts

- **Date:** 2026-12-30
- **Status:** Accepted product direction; implementation pending

### Context

The CLI is intended for both direct developer use and automation, including workflows that keep AI-assistant context aligned with a project’s chosen components. Human-readable terminal output alone is unsuitable as a reliable integration interface.

### Decision

Provide a documented machine-readable `--json` output contract and an optional `agent sync` workflow as planned capabilities. Their schemas, command syntax, and file-update semantics must be defined before implementation is treated as stable.

### Consequences

- Machine-readable output should be versioned or changed compatibly and tested independently of terminal presentation.
- `agent sync` must document what it reads and writes and must avoid silently overwriting user-authored content.
- Neither capability is available in the current repository; examples in the ecosystem vision are not executable commands here.

## ADR-005: Use Domain-Driven Design to shape the domain model and boundaries

- **Date:** 2026-12-30
- **Status:** Accepted design direction; implementation pending

### Context

The planned CLI spans project scaffolding, component metadata, environment diagnostics, AI guidance synchronization, and documentation navigation. Treating every command as an independent handler risks duplicating domain rules and blurring the boundary between verified Modest IoT knowledge and filesystem, process, or terminal behavior. The Nano Framework's central vocabulary is device-oriented: `Device` coordinates sensors and commands, `Sensor` represents an input, and `Actuator` responds to commands. The user stories define product outcomes, while the class diagram is intended to make a reviewable starting model visible.

### Decision

Use Domain-Driven Design (DDD) as the strategic and tactical approach for design. Strategically, name bounded contexts around distinct responsibilities and keep their language and contracts explicit. Project Design and Scaffolding and Component Catalog are the primary product contexts; Environment Diagnostics, AI Guidance Synchronization, and Documentation Navigation are supporting contexts. Within the product model, keep `Device` central and represent its `Sensor` inputs and `Actuator` outputs as distinct roles; model connectivity as a separate integration selection. These are logical boundaries within a planned single CLI, not a decision to create separate deployable services.

Tactically, model only domain concepts and invariants justified by the stories. Use aggregates to protect consistency boundaries, value objects for validated selections and identifiers, repositories where aggregate persistence is needed, and domain services for policies that do not belong to one entity. Application services coordinate use cases; interfaces for external dependencies are implementation-level boundary choices, not DDD patterns. DDD does not prescribe ports-and-adapters or Clean Architecture, so this decision does not treat “ports” as DDD terminology. Model the CLI contract separately from the domain: command and parameter specifications describe positional arguments and options, while a parsed command request captures supplied values for mapping into typed domain selections. The proposed `--build-integration` and `--board` values map to build and hardware selections; optional `--ide` and `--simulator` values remain separate. The compatibility policy—not the parser—determines whether the complete selection is supported. Keep terminal, process, template-rendering, and filesystem concerns outside the domain model; do not make it depend on Typer, Jinja2, or a particular storage format. Where bounded contexts use a concept with the same meaning and invariants, a narrowly scoped Shared Kernel may hold that agreed subset of the model. The participating contexts coordinate changes to it; a Shared Kernel is not an additional catch-all bounded context. If meanings or rules differ, keep context-specific models and translate through explicit boundary contracts. The initial proposed model is recorded in [the conceptual class diagram](class-diagram.puml).

### Consequences

- User stories and their acceptance criteria remain the source of product behavior; the diagram is a changeable design hypothesis, not a second specification.
- Context names and contracts should be reviewed as the verified catalog, supported platforms, and implementation become concrete. Share only explicitly agreed concepts through a narrowly scoped Shared Kernel with coordinated changes; otherwise keep internal domain objects separate and translate through explicit boundary contracts.
- Do not add DDD patterns ceremonially. Prefer the simplest design that preserves explicit business rules, testability, and context boundaries.
- The diagram and this decision do not claim that any class, aggregate, command, or bounded context has been implemented or validated.

## ADR-006: Gate project support on a versioned compatibility matrix

- **Date:** 2026-12-30
- **Status:** Accepted product direction; implementation pending

### Context

The proposed `miot init` values mix framework editions, build integrations, board targets, IDEs, and simulators. Treating them as one interchangeable platform choice would imply combinations that the framework release evidence does not establish. Component and resource constraints also vary independently of the edition/build integration/board selection.

### Decision

Use the [Supported Combination Matrix](compatibility-matrix.md) as the authoritative proposed Phase 1 compatibility baseline. Reference framework support by explicit release; distinguish build integrations and board targets from IDEs and simulator overlays; and accept a project request only when its full selection is present in versioned, verified compatibility metadata. For the `v2.1.0` baseline, Arduino CLI and PlatformIO are candidate integrations pending `miot` validation, selected Wokwi scenarios are conditional overlays, native CMake is not a Phase 1 integration, and native ESP-IDF remains unsupported. Arduino IDE and CLion are IDE choices rather than build integrations.

### Consequences

- Framework-level distribution evidence is necessary but not sufficient to claim `miot` support; generated output must be validated for the exact release and integration.
- Unknown, unsupported, or unverified edition, integration, board, component, IDE, simulator, or resource combinations must be rejected before project files are written.
- A matrix change must cite its framework release and verification evidence. Simulation, compilation, physical-device behavior, and electrical safety remain separate claims.
- The decision does not claim that the CLI, catalog metadata, or any generated project has been implemented or validated.

## References

- [Modest IoT ecosystem roadmap](https://modest-iot.com/docs/ecosystem/roadmap)
- [Modest IoT Nano Framework](https://github.com/modest-iot/modest-iot-nano-framework)
- Modest IoT Ecosystem Vision, version 2.1.0, section 3 (CLI), maintained in the internal ecosystem documentation.