# Architecture Decision Records

This document records the intended architectural direction for Modest IoT CLI (`miot`). Because the repository is still an early scaffold, the records below capture product decisions from the Modest IoT ecosystem vision; they do not imply that the architecture has been implemented or validated in code.

## Index

| ID | Decision | Status |
|---|---|---|
| ADR-001 | Keep the CLI focused on Modest IoT scaffolding and verification | Accepted direction; implementation pending |
| ADR-002 | Use Python, Typer, and Jinja2 as the planned technology stack | Accepted direction; implementation pending |
| ADR-003 | Drive generation from component metadata and templates | Accepted direction; implementation pending |
| ADR-004 | Treat machine-readable output and agent synchronization as explicit contracts | Accepted direction; implementation pending |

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

Generated projects need to reflect selected sensors, actuators, connectivity, framework edition, and development platform. Duplicating these rules across command handlers would make changes difficult to review and keep consistent.

### Decision

Use explicit component metadata together with templates as the planned basis for generating project files. The CLI should consume the framework’s public interfaces and metadata; it should not modify the Nano Framework itself as a side effect of project generation.

### Consequences

- The metadata schema, template boundaries, validation rules, and compatibility model must be defined before the generator is considered stable.
- Generated names and configuration should be traceable to declared metadata rather than hidden assumptions.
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

## References

- [Modest IoT ecosystem roadmap](https://modest-iot.com/docs/ecosystem/roadmap)
- [Modest IoT Nano Framework](https://github.com/modest-iot/modest-iot-nano-framework)
- Modest IoT Ecosystem Vision, version 2.1.0, section 3 (CLI), maintained in the internal ecosystem documentation.