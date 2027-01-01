# Architecture Decision Records

This document records accepted architectural decisions for Modest IoT CLI (`miot`). Acceptance describes the chosen direction, not the implementation status. The index separates each decision's status from current implementation coverage; project support remains limited to the exact evidence-backed selection documented in the [compatibility matrix](compatibility-matrix.md).

## Index

| ID | Decision | Status | Current implementation coverage |
|---|---|---|---|
| ADR-001 | Keep the CLI focused on Modest IoT scaffolding and verification | Accepted | Partial: CLI foundation, catalog, and narrow project generation exist; build and upload remain external. |
| ADR-002 | Use Python, Typer, and Jinja2 as the planned technology stack | Accepted | Partial: the Python/Typer CLI package is implemented; distribution support remains unverified. |
| ADR-003 | Generate projects from verified metadata and target conventions | Accepted | Partial: versioned metadata and one evidence-backed generated target exist; broader target layouts remain pending. |
| ADR-004 | Treat machine-readable output and agent synchronization as explicit contracts | Accepted | Partial: JSON contracts are implemented for current commands; `agent sync` remains planned. |
| ADR-005 | Apply domain modeling selectively to core project rules | Accepted | Guidance is applied selectively; the class diagram now maps implemented structures alongside a clearly marked planned target model. |
| ADR-006 | Make project support claims evidence-based | Accepted | Partial: one exact selection has generated-output and compilation evidence; broader support claims remain gated. |

## ADR-001: Keep the CLI focused on Modest IoT scaffolding and verification

- **Date:** 2026-12-30
- **Status:** Accepted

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
- **Status:** Accepted

### Context

The CLI needs a cross-platform command-line interface, a maintainable way to generate project files, and a technology direction compatible with the broader Modest IoT Python tooling.

### Decision

The planned stack targets Python 3.12 or newer, with Typer for the command-line interface and Jinja2 for project templates. JSON or YAML files are the proposed format for component metadata. Initial Python and runtime dependency constraints are declared in `pyproject.toml` and remain subject to validation during implementation.

### Consequences

- The package declares its Python and runtime dependency constraints; each claimed release should verify them against its supported environments.
- Templates and metadata should be reviewed as product inputs, with validation for malformed or incompatible values.
- The installable Typer CLI foundation is implemented; this decision does not by itself establish public-release or cross-platform distribution support.

## ADR-003: Generate projects from verified metadata and target conventions

- **Date:** 2026-12-30
- **Status:** Accepted

### Context

`miot init` must turn a developer's selections into a useful starting project without inventing framework APIs or confusing an editor or simulator with the build workflow. Different build integrations have different project conventions, and support for a framework/component combination must be grounded in evidence.

### Decision

Use reviewed component metadata and templates as the basis for generating projects. Validate the complete request against support evidence before writing files, and generate only files required by the selected, supported workflow. Generated source and configuration follow that workflow's documented conventions; optional IDE or simulator choices do not redefine the build integration. The current metadata and renderer support one exact target; extensions and additional layouts require their own generated-project checks. The CLI consumes the framework's public interfaces; project generation does not modify the Nano Framework.

### Consequences

- The catalog and generation rules need enough documented evidence to explain why a selection and generated file are supported; a general-purpose metadata engine is not required in advance.
- Generated source and configuration must be checked against the selected framework release and build workflow before that combination is called supported.
- Optional IDE and simulator files are generated only when requested and when their relevant workflow and scenario are verified; machine-local IDE state is not generated by default.
- Do not duplicate settings across generated files or claim component/API support that has not been checked against the relevant framework release.

## ADR-004: Treat machine-readable output and agent synchronization as explicit contracts

- **Date:** 2026-12-30
- **Status:** Accepted

### Context

The CLI is intended for both direct developer use and automation, including workflows that keep AI-assistant context aligned with a project’s chosen components. Human-readable terminal output alone is unsuitable as a reliable integration interface.

### Decision

Provide a documented machine-readable `--json` output contract and an optional `agent sync` workflow. Their schemas, command syntax, and file-update semantics must be defined before implementation is treated as stable.

### Consequences

- Machine-readable output should be versioned or changed compatibly and tested independently of terminal presentation.
- The command syntax, exit codes, and schema-v1 payloads are defined in the [CLI and JSON contract](cli-contract.md); JSON results are implemented for the current commands, while a public release remains pending.
- `agent sync` must document what it reads and writes and must avoid silently overwriting user-authored content.
- Synchronization remains optional and does not imply a required AI service or network connection; any such requirement must be explicit.
- `catalog` and `init` support the documented JSON result contract. `agent sync` is not implemented; ecosystem-vision examples for it are not executable commands here.

## ADR-005: Apply domain modeling selectively to core project rules

- **Date:** 2026-12-30
- **Status:** Accepted

### Context

`miot` is a focused developer CLI whose main product rules concern supported project selections, Modest IoT device components, and the project files needed to get started. It also has utility capabilities such as diagnostics, documentation navigation, distribution, and optional AI-guidance synchronization; these do not automatically require separate domain models. The Nano Framework's vocabulary is device-oriented: `Device` coordinates sensors and commands, `Sensor` represents an input, and `Actuator` responds to commands.

### Decision

Use DDD as a lightweight design aid for the core vocabulary and rules, especially project compatibility and the component catalog. Preserve the framework's `Device`, `Sensor`, and `Actuator` distinctions, and keep connectivity as a separate integration concern. Treat a bounded context as a boundary around a distinct model and language, not as a synonym for a CLI command, feature, or Python package; establish or split contexts only when implementation reveals meaningful differences in rules or vocabulary. The product remains one CLI application unless evidence creates a separate deployment need.

Keep terminal parsing, process inspection, template rendering, and filesystem access as implementation concerns rather than domain rules. The parser describes supplied values; project policy decides whether the complete selection is supported. Prefer explicit `CommandHandler` naming for request processing: the CLI maps input to a typed command, and its responsible handler returns the outcome synchronously. Give each command its own concrete handler with a `handle(command)` method; a generic Python protocol may define the shared typing contract, but a handler should not accumulate overloads for unrelated commands. Python's `typing.overload` declarations do not provide runtime dispatch. If command routing is later useful, keep it in a separate dispatcher that selects the responsible handler. Use `EventHandler` naming only for handlers that react to an event that has already occurred; a generic Python protocol may define the shared `handle(event)` typing contract without prescribing concrete event handlers or an event workflow. These names clarify application responsibilities but do not by themselves prescribe Clean Architecture or require command/event buses. Queries may remain direct. Choose the simplest Python structures that express the actual invariants. Aggregates, repositories, domain services, shared models, dispatchers, and event mechanisms are options only when a concrete consistency, persistence, or coordination need justifies them. DDD does not prescribe ports-and-adapters or Clean Architecture. The class diagram is a living design aid with two explicit views: an implementation view that tracks current code and a planned target view that guides evolution without prescribing every depicted class.

### Consequences

- User stories and acceptance criteria remain the source of product behavior; use the diagram to guide design and implementation structure without replacing those requirements.
- Keep the implemented view in `docs/class-diagram.puml` synchronized with actual module names, types, and important dependencies as features land; label target-only concepts as planned.
- Revisit context boundaries and terminology when concrete rules and change needs are known; do not create a Shared Kernel unless multiple proven contexts share the same meaning and invariants.
- Prefer a small, testable implementation over DDD patterns that add indirection without protecting a real rule.
- The planned target view does not require every depicted class or context to exist in code; implementation structures should be judged by whether they protect demonstrated rules.

## ADR-006: Make project support claims evidence-based

- **Date:** 2026-12-30
- **Status:** Accepted

### Context

The framework's published availability does not by itself prove that a `miot`-generated project works for a particular release, board, build workflow, or component combination. IDE and simulator choices are related to, but distinct from, the build workflow. Unsupported claims would mislead developers trying to start and build a device project.

### Decision

Use the [Supported Combination Matrix](compatibility-matrix.md) to record the proposed baseline and the evidence for each support claim. Keep framework edition, build workflow, and hardware board distinct from optional IDE and simulator choices. Accept a project request only when its full relevant selection has been verified for the declared framework release; reject unsupported or unverified combinations rather than silently generating a misleading project. The matrix's current candidates and exclusions are proposals, not permanent implementation constraints.

### Consequences

- Framework-level availability is evidence for investigation, not proof of a supported generated project; validate the generated output for the release and workflow before making that claim.
- Validate all request dimensions that affect generated output before writing files; do not imply that a valid build workflow makes every board, component, or optional overlay compatible.
- Keep the support matrix current with release references and verification evidence. Metadata checks, compilation, simulation, physical-device behavior, and electrical safety are separate claims.
- The exact status-indicator selection has reviewed generated-output and compilation evidence as recorded in the compatibility matrix. Other selections remain unsupported until their own evidence is reviewed; no physical-device qualification is claimed.

## References

- [Modest IoT ecosystem roadmap](https://modest-iot.com/docs/ecosystem/roadmap)
- [Modest IoT Nano Framework](https://github.com/modest-iot/modest-iot-nano-framework)
- Modest IoT Ecosystem Vision, version 2.1.0, section 3 (CLI), maintained in the internal ecosystem documentation.