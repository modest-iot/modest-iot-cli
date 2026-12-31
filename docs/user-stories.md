# Modest IoT CLI User Stories

> **Status:** These stories describe product goals for the planned `miot` CLI. They are not a statement that the features have been implemented or released.

The stories reflect the Modest IoT direction: help developers start with the right device and project structure, keep the stack local-first where possible, and make ecosystem-specific guidance complement existing tools. They are the product requirements that should drive implementation and tests; each acceptance criterion uses Given-When-Then, third-person present-tense statements and focuses on observable outcomes rather than interaction or presentation details. To keep stories reviewable and useful for implementation planning, each has no more than six acceptance criteria; concerns that need more detail are separated into cohesive stories rather than compressed together. The structure and evidence-based scope take the Modest IoT Nano Framework's [user stories](https://github.com/modest-iot/modest-iot-nano-framework/blob/main/docs/user-stories.md), [ADRs](https://github.com/modest-iot/modest-iot-nano-framework/blob/main/docs/adrs.md), and [project documentation](https://github.com/modest-iot/modest-iot-nano-framework) as references; firmware-specific requirements do not automatically become CLI requirements.

The commands and option names below describe the proposed interface summarized in the [README](../README.md), not additional flags or defaults. The [Supported Combination Matrix](compatibility-matrix.md) records the proposed edition/build integration/board baseline; versioned compatibility metadata must define which complete selections are supported. The former `--platform` grouping is split into build integration, board, optional IDE, and optional simulator selections. Criteria state required behavior while leaving exact interaction details and unspecified command syntax open for design.

## Domain-driven design

Domain-Driven Design (DDD) is the intended strategic and tactical design approach. The bounded contexts below establish separate areas of responsibility and vocabulary; they are proposed boundaries, not claims about implemented packages or services. The CLI is expected to remain a single deployable application unless implementation evidence justifies otherwise.

| Bounded context | Responsibility | Related stories / proposed command |
|---|---|---|
| Project Design and Scaffolding | Define and validate a requested project, then produce a repeatable project structure. | US-01, US-02, US-04, US-05 / `miot init` |
| Component Catalog | Own discoverable component definitions and their verified constraints. | US-03, US-08 / `miot catalog` |
| Environment Diagnostics | Report local tool, manifest, and declared ecosystem compatibility facts. | US-09 / `miot doctor` |
| AI Guidance Synchronization | Select and safely apply versioned assistant guidance to a project. | US-07 / `miot agent sync` |
| Documentation Navigation | Direct users to the canonical documentation without coupling docs access to project generation. | US-10 / `miot docs` |
| Distribution and Installation | Package and deliver the same CLI through operating-system-appropriate channels. | US-11, US-12, US-13 / release channels |

The implementation should keep a precise vocabulary across stories, acceptance criteria, metadata, diagnostics, and generated output. The framework's core device model is central: a `Device` composes sensor inputs and actuator outputs, while connectivity is a separate integration concern. The CLI should preserve these roles in its project model and generated output rather than flattening them into an undifferentiated component list; exact generated APIs remain subject to release-specific verification. A Shared Kernel is a narrowly scoped subset of the model jointly governed by the bounded contexts that use it, not a separate catch-all bounded context. Candidate shared concepts such as component identifiers, framework editions, build integrations, and board identifiers belong there only if their meanings and invariants are identical across those contexts; IDE and simulator selections remain distinct. Changes to the shared subset require coordination. Other cross-context data should pass through explicit boundary contracts and be translated into each context's model. DDD patterns such as aggregates, value objects, repositories, and domain services should be introduced only where they protect domain invariants; interface and dependency-boundary mechanisms are architectural choices, not DDD patterns. The accompanying [conceptual class diagram](class-diagram.puml) is a starting hypothesis to refine as requirements and verified framework interfaces become clearer.

The command-line contract is also part of the design model. Command and parameter specifications describe the command name, positional arguments or options, value types, and requiredness; a command request captures supplied values before they are mapped into typed project selections. The proposed `--build-integration` and `--board` selections define the build and hardware target; optional `--ide` and `--simulator` values do not change either one. A canonical board selection resolves through versioned `BoardProfile` metadata to integration-specific target IDs and, when needed, a simulator board ID. Selecting Wokwi requests a simulation overlay; compatibility metadata resolves a verified scenario from the board and component selections rather than accepting arbitrary diagram input. Sensor, actuator, and connectivity identifiers must resolve through the catalog. CLI parsing defines input shape, but compatibility policy determines whether the complete selection is supported; those responsibilities should not be duplicated in terminal-specific code. Exact option names and values remain proposals until implementation validation.

Project generation should distinguish firmware layout, build manifest, and any separate environment configuration. An Arduino sketch is a folder with a primary `.ino` file matching the folder name; Arduino CLI also supports an optional `sketch.yaml` project file with build profiles. A PlatformIO project uses `platformio.ini` and a separate C++ entry point (commonly `src/main.cpp`). These layouts are selected by the build integration, not the IDE, and environment settings should not be duplicated across generated files. CLion can open a PlatformIO project through its PlatformIO integration without making CLion-specific metadata part of the generated project. A native CMake project is a separate build integration, not an IDE setting; its `CMakeLists.txt` is a build manifest, while `CMakeFiles/` is generated build state and is not scaffold input. A Wokwi `wokwi.toml` references expected build outputs, while `diagram.json` describes the simulated circuit; they are separate files and require a verified board/component scenario. Wokwi does not build the firmware. Exact generated files and formats are implementation decisions gated by release-specific validation.

## US-01: Define a supported project request

**As a** developer new to Modest IoT, **I want** my project selections validated against documented requirements and compatibility, **so that** I know whether the requested target is supported before generation begins.

**Acceptance criteria**

- **Given** a project request omits a selection required by its target, **when** `miot init <name>` validates the request, **then** it identifies the missing selection and produces no project until the selection is supplied.
- **Given** an option receives a value outside its documented values, **when** `miot init <name>` validates the request, **then** it identifies the option and rejected value instead of silently substituting another value.
- **Given** each supplied `--edition`, `--build-integration`, `--board`, `--sensor`, `--actuator`, and `--connectivity` value is recognized, **when** `miot init <name>` evaluates those values together with any optional IDE or simulator selection, **then** it accepts the request only if the full selection is a verified supported combination for the selected framework release.
- **Given** individually recognized option values form an unsupported edition/build-integration, board, component, IDE, or simulator combination, **when** `miot init <name>` validates the request, **then** it identifies the incompatible selections and produces no partial project.
- **Given** an edition/build integration/board selection is only a candidate in the [Supported Combination Matrix](compatibility-matrix.md), **when** `miot init <name>` evaluates the request, **then** it does not claim support until generated output for the selected framework release, board, and integration has been validated.

## US-02: Generate a project from a validated request

**As a** developer with a supported project request, **I want** `miot init` to generate a consistent starting structure, **so that** I can begin development without copying and adapting examples by hand.

**Acceptance criteria**

- **Given** a valid request specifies `--connectivity none`, **when** generation completes, **then** the project contains no selected connectivity driver or connectivity configuration.
- **Given** a valid project request, **when** generation completes, **then** Arduino CLI output uses a sketch folder with its matching primary `.ino` while PlatformIO output uses its manifest and C++ source layout, records the framework edition, build integration, and board, represents the device through its selected sensors and actuators, and keeps connectivity separate.
- **Given** the selected framework release and target have verified CQRS, `SamplingScheduler`, or zero-heap patterns and public APIs, **when** generation produces applicable code, **then** that code follows only the verified patterns and APIs.
- **Given** the project destination already contains files, **when** `miot init <name>` evaluates the request, **then** it follows a documented collision policy, preserves user-owned files, and does not leave a partial project after a rejected request.
- **Given** generation completes without build or hardware qualification, **when** the generated project records its verification state, **then** it does not identify the code as built or hardware-qualified.
- **Given** a request includes Wokwi for a verified scenario, **when** generation completes, **then** `wokwi.toml` references the expected firmware output for the selected build integration and `diagram.json` describes the selected board and supported components; an unverified scenario is rejected without emitting either file.

## US-03: Select device components

**As a** device developer, **I want** to define a `Device` using supported sensors and actuators, **so that** generated code and configuration reflect the input and output roles my device needs.

**Acceptance criteria**

- **Given** the catalog contains supported sensor, actuator, or connectivity definitions, **when** a developer runs `miot catalog`, **then** the command lists the supported entries and their verified configuration and compatibility facts.
- **Given** a developer runs `miot catalog --json`, **when** the command returns the catalog, **then** it emits the same catalog data in the documented stable JSON schema without mixing human-formatted prose into the JSON result.
- **Given** catalog metadata does not define a value or a field does not apply to an entry, **when** `miot catalog` reports that entry, **then** it does not invent a value or imply an unsupported constraint.
- **Given** a project request contains valid sensor, actuator, and connectivity selections, **when** generation completes, **then** the device configuration preserves sensor and actuator roles and applies connectivity as a separate integration, using the catalog constraints.
- **Given** a project request contains an unknown or unavailable component, **when** `miot init <name>` validates the request, **then** it rejects the component before writing project files.
- **Given** metadata defines a component's edition, build-integration, board constraints, and required configuration, **when** that component is selected, **then** the generated project uses the declared constraints and configuration without guessing missing values.

## US-04: Catch configuration conflicts

**As a** developer wiring a device, **I want** the CLI to check component and pin choices, **so that** common conflicts are visible before I build or connect hardware.

**Acceptance criteria**

- **Given** metadata declares that selected components or option values conflict over a pin, bus, address, or other constrained resource, **when** `miot init <name>` or a supported configuration check validates them together, **then** it identifies the conflicting selections and declared resource.
- **Given** validation identifies a conflict, **when** it reports the rejected request, **then** it explains the conflict and provides an actionable correction without generating a partial project.
- **Given** selected values do not violate any constraints represented in metadata, **when** metadata-based validation completes, **then** it reports only that those declared checks pass and does not imply electrical safety or hardware testing.
- **Given** metadata does not define a constraint for a selected component or resource, **when** the configuration is checked, **then** the CLI does not claim that the unmodeled conflict is absent.

## US-05: Keep using my preferred build tool

**As a** developer using a supported build integration and IDE, **I want** generated project files to preserve the build workflow independently of my editor, **so that** I can continue using my familiar tools without duplicate project configuration.

**Acceptance criteria**

- **Given** implementation establishes supported project targets and tool versions, **when** the project documentation is updated, **then** it records those targets and versions.
- **Given** a project workflow requires compilation, upload, or device debugging, **when** that operation is performed, **then** the selected ecosystem tool performs it and the CLI does not claim to replace that tool.
- **Given** a request specifies an unsupported tool or edition/build-integration/board combination, **when** the request is validated, **then** the unsupported choice is identified and is not treated as supported.
- **Given** a developer opens a PlatformIO project in CLion, **when** the project is generated, **then** `platformio.ini` remains the build-project input and no separate CLion-owned project state is required by `miot`.
- **Given** a request selects native CMake, **when** the compatibility policy evaluates it, **then** it is rejected unless CMake is explicitly supported; `CMakeLists.txt` is treated as a build manifest, not CLion metadata, and `CMakeFiles/` is not scaffolded.

## US-06: Use the CLI in automation

**As a** CI maintainer, **I want** predictable non-interactive behavior and machine-readable results, **so that** project generation and verification can be used in scripts.

**Acceptance criteria**

- **Given** a command runs without interactive input and requires values, **when** one or more required values are missing, **then** it reports the missing values and exits without waiting for input or leaving partial output.
- **Given** a command supports machine-readable output and the developer requests it, **when** the command returns a result, **then** it conforms to the documented stable schema and does not mix human-formatted prose into the JSON result.
- **Given** a developer supplies an unknown option, an invalid value, or an incompatible combination, **when** the command validates its arguments, **then** it reports the rejected input and returns a failure status without applying the requested operation.
- **Given** an operation succeeds or fails, **when** it completes, **then** its result and process exit status consistently represent that outcome.
- **Given** an operation encounters an error involving sensitive values, **when** it produces error details, **then** those details do not expose credentials or other sensitive values.

## US-07: Keep AI-assisted context aligned

**As a** developer using an AI coding assistant, **I want** a documented way to synchronize relevant project context, **so that** suggestions reflect the selected framework components and project rather than stale assumptions.

**Acceptance criteria**

- **Given** a developer selects a supported `agent sync` scope and destination, **when** synchronization runs, **then** it applies only the selected guidance pack and follows its documented create, update, and conflict behavior.
- **Given** a destination contains user-authored or unrecognized content, **when** synchronization evaluates that destination, **then** it preserves that content and reports any conflict rather than silently overwriting it.
- **Given** a project declares a framework edition or version and guidance packs declare their applicable edition or version, **when** synchronization selects a pack, **then** it uses a matching pack or reports that no compatible pack is available instead of substituting an unrelated pack.
- **Given** synchronization applies a guidance pack, **when** it updates the project, **then** it records the pack source and version.
- **Given** network access or an AI service is needed to obtain or apply a pack, **when** the workflow is documented, **then** that requirement and any network activity are explicit; synchronization does not silently invoke an AI service.

## US-08: Maintain the component catalog

**As a** project maintainer, **I want** component metadata and templates to be reviewable and validated, **so that** generated projects stay consistent with the framework’s public interfaces.

**Acceptance criteria**

- **Given** a metadata format is adopted, **when** catalog maintenance begins, **then** its format, ownership, and compatibility rules are documented.
- **Given** a catalog change is proposed, **when** it is reviewed, **then** it can be reviewed independently from generated output and includes tests for validation or generation behavior.
- **Given** an API symbol or framework feature is unverified, **when** catalog data or generated code is prepared, **then** it neither invents that symbol nor claims support for that feature.

## US-09: Diagnose the local development environment

**As a** developer setting up a Modest IoT project, **I want** `miot doctor` to check the relevant local toolchain and project compatibility, **so that** I can identify setup problems before entering a build-integration-specific workflow.

**Acceptance criteria**

- **Given** a project manifest declares a build integration and board, **when** `miot doctor` checks the environment, **then** it checks tools relevant to that target and distinguishes required tools from optional or irrelevant tools, including applicable `pio`, `idf.py`, `arduino-cli`, and Wokwi CLI installations.
- **Given** a project manifest omits or declares an unsupported build integration or board, **when** `miot doctor` evaluates the project, **then** it reports the missing or unsupported declaration instead of guessing which toolchain is required.
- **Given** a project manifest and Ecosystem Train are declared, **when** `miot doctor` checks them, **then** it evaluates manifest validity and train compatibility separately from compilation, upload, and hardware checks.
- **Given** an authoritative train/version source and verified support rules are available, **when** compatibility with `2027.1` is checked, **then** the result is based on those sources; otherwise, the compatibility check is identified as unavailable.
- **Given** a required tool is missing or a check fails, **when** `miot doctor` reports the result, **then** it identifies the observed condition and a practical next step without installing or modifying tools.

## US-10: Find canonical Modest IoT documentation

**As a** CLI user, **I want** `miot docs` to open or print the canonical documentation address, **so that** I can move from a command to trusted guidance with minimal effort.

**Acceptance criteria**

- **Given** a canonical documentation URL is configured, **when** a developer runs `miot docs` normally, **then** the command opens that URL when a browser is available or reports the URL as a useful fallback when it is not.
- **Given** a developer runs `miot docs --json`, **when** the command returns the documentation destination, **then** it emits the exact canonical URL in the documented JSON schema without opening a browser.
- **Given** multiple operations depend on the documentation destination, **when** the destination changes, **then** each operation uses the centrally configured URL and the canonical destination remains documented.

## US-11: Install the CLI across operating systems

**As a** Python developer on Windows, macOS, or Linux, **I want** to install `miot` as a command-line application, **so that** I can use the same CLI without relying on an operating-system-specific distribution channel.

**Acceptance criteria**

- **Given** the Python package is built, **when** its metadata is inspected, **then** it exposes the `miot` command and declares the supported Python version and runtime dependencies.
- **Given** an isolated application installer is supported, **when** installation documentation is published, **then** it covers installation, update, and removal through an installer such as `pipx` or `uv tool`.
- **Given** Windows, macOS, or Linux support is claimed, **when** a release is verified, **then** installation and command invocation pass CI or an equivalent release check for that operating system.
- **Given** installation documentation covers command-path problems, **when** it describes resolution steps, **then** it does not imply that `miot` installs or replaces platform build tools.

## US-12: Install the CLI with Homebrew

**As a** macOS or Linux developer who uses Homebrew, **I want** to install and update `miot` through a Homebrew formula, **so that** it fits the package-management workflow I already use.

**Acceptance criteria**

- **Given** Homebrew is offered as a distribution channel, **when** supported operating systems are listed, **then** it is supplementary for supported macOS and Linux environments and is not presented as the native Windows path.
- **Given** a Python CLI release is published, **when** its Homebrew formula is updated, **then** the formula installs that release rather than a separate implementation.
- **Given** Homebrew support is claimed for an environment, **when** a release is verified, **then** formula installation, invocation, and upgrade pass checks for that documented environment.
- **Given** distribution guidance covers Windows, **when** it describes installation channels, **then** it identifies the Python package as the cross-platform option and labels any WSL instructions explicitly.

## US-13: Run the CLI without installing Python (deferred)

**As a** developer who cannot or does not want to install Python, **I want** a standalone `miot` executable, **so that** I can use the CLI with fewer runtime prerequisites.

**Acceptance criteria**

- **Given** user demand and release-maintenance capacity have not justified a standalone channel, **when** distribution options are evaluated, **then** standalone executables remain deferred.
- **Given** standalone executables are released, **when** artifacts are built for a documented operating system and architecture, **then** they are built and tested on a native runner for that target and are not represented as cross-compiled artifacts from another operating system.
- **Given** a standalone artifact is released, **when** its release notes are published, **then** they identify supported operating systems and architectures and provide integrity and platform-specific installation guidance.
- **Given** the standalone distribution is available, **when** it performs a CLI operation, **then** its behavior matches the Python package and it does not bundle or replace external device toolchains.

## Out of scope

- Replacing `arduino-cli`, PlatformIO (`pio`), ESP-IDF (`idf.py`), or their build and upload workflows.
- Guaranteeing that a project will compile or work on physical hardware solely because scaffolding succeeded.
- Treating roadmap capabilities as supported before implementation and verification.