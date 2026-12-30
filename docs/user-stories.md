# Modest IoT CLI User Stories

> **Status:** These stories describe product goals for the planned `miot` CLI. They are not a statement that the features have been implemented or released.

The stories reflect the Modest IoT direction: help developers start with the right device and project structure, keep the stack local-first where possible, and make ecosystem-specific guidance complement existing tools. They are intended to guide discovery and implementation; each acceptance criterion needs validation against supported platforms as the CLI is built.

## US-01: Start a Modest IoT project

**As a** developer new to Modest IoT, **I want** to choose a project target and generate a starting structure, **so that** I can begin with a consistent foundation instead of copying and adapting examples by hand.

**Acceptance criteria**

- The CLI explains available project targets and requires or interactively gathers the information needed for generation.
- The generated project identifies the framework and platform choices it was created for.
- Unsupported combinations are rejected with an actionable explanation rather than producing a misleading project.
- The CLI does not claim that generated code has been built or hardware-qualified unless that verification actually occurred.

## US-02: Select device components

**As a** device developer, **I want** to select supported sensors and actuators, **so that** generated code and configuration start from the components my device needs.

**Acceptance criteria**

- Component names and supported configuration are discoverable before generation.
- Generated references and configuration correspond to the selections made.
- Unknown or unavailable components are reported before files are written where practical.
- A component’s platform constraints and required configuration are surfaced rather than silently guessed.

## US-03: Catch configuration conflicts

**As a** developer wiring a device, **I want** the CLI to check component and pin choices, **so that** common conflicts are visible before I build or connect hardware.

**Acceptance criteria**

- The CLI reports conflicts it can establish from declared component metadata.
- A diagnostic identifies the conflicting choices and gives a useful correction path.
- The CLI distinguishes metadata-based checks from physical validation and does not imply that a wiring plan is electrically safe or hardware-tested.

## US-04: Keep using my preferred build tool

**As an** Arduino, PlatformIO, or ESP-IDF developer, **I want** generated project files to work with the relevant ecosystem tool, **so that** I can continue using my familiar build, upload, and debugging workflow.

**Acceptance criteria**

- Generated project targets and supported tool versions are documented once implementation establishes them.
- The CLI delegates compilation, upload, and device debugging to the selected tool rather than claiming to replace it.
- Unsupported tools or edition/platform combinations are clearly identified.

## US-05: Use the CLI in automation

**As a** CI maintainer, **I want** predictable non-interactive behavior and machine-readable results, **so that** project generation and verification can be used in scripts.

**Acceptance criteria**

- Supported commands have a non-interactive path and clearly defined required inputs.
- The planned `--json` output has a documented, stable schema and is separate from human-oriented terminal presentation.
- Success and failure conditions are represented consistently, including meaningful process exit status.
- Errors do not expose credentials or other sensitive values.

## US-06: Keep AI-assisted context aligned

**As a** developer using an AI coding assistant, **I want** a documented way to synchronize relevant project context, **so that** suggestions reflect the selected framework components and project rather than stale assumptions.

**Acceptance criteria**

- Any future `agent sync` workflow has an explicit scope, output location, and update behavior.
- Generated guidance identifies its source and does not silently overwrite unrelated user-authored files.
- The workflow is optional and does not require an AI service or network connection unless explicitly documented.

## US-07: Maintain the component catalog

**As a** project maintainer, **I want** component metadata and templates to be reviewable and validated, **so that** generated projects stay consistent with the framework’s public interfaces.

**Acceptance criteria**

- Metadata format, ownership, and compatibility rules are documented when adopted.
- Catalog changes are reviewable independently from generated output and include tests for validation/generation behavior.
- The CLI does not invent API symbols or claim support for framework features that have not been verified.

## Out of scope

- Replacing `arduino-cli`, PlatformIO (`pio`), ESP-IDF (`idf.py`), or their build and upload workflows.
- Guaranteeing that a project will compile or work on physical hardware solely because scaffolding succeeded.
- Treating roadmap capabilities as supported before implementation and verification.