# Planned CLI and JSON Contract

> **Status:** This is the planned interface contract for implementation, not an available or supported command. The repository does not yet contain a working `miot` CLI. Product behavior remains governed by the [user stories](user-stories.md), and supported project combinations by the [compatibility matrix](compatibility-matrix.md).

This document defines command syntax, input rules, process exit codes, and the stable JSON result shape. It does not claim that any edition, integration, board, component, guidance pack, or generated project is supported. A recognized option value can still be rejected by compatibility validation.

## Invocation rules

- The command name comes first. `--json` is an option on each leaf command and is written after that command, for example `miot catalog --json`; `miot --json catalog` is not part of this contract.
- Options may appear in any order after the leaf command. Repeating a scalar option, supplying an unknown option, or supplying an unknown enum token is an input error; the CLI does not silently choose or substitute a value.
- Required input is never prompted for. Missing values and malformed input fail before the operation runs.
- `PATH` values use the host operating system's path syntax. Paths returned in JSON are normalized relative to the command's project or destination root and use `/` separators.
- Framework releases are not selected with a CLI option. A configured, explicit release source supplies the release for each edition; a missing mapping is a configuration/input error, never an implicit “latest” release.
- Component IDs and board IDs are opaque catalog identifiers. Their existence and compatibility are checked against versioned metadata, not inferred from their spelling.
- `-h` and `--help` display help and exit `0`; they do not dispatch a command and do not produce a JSON result.

## Command syntax

### `miot init`

```text
miot init NAME
  --edition EDITION
  --build-integration INTEGRATION
  --board BOARD_ID
  [--sensor COMPONENT_ID]...
  [--actuator COMPONENT_ID]...
  [--connectivity COMPONENT_ID|none]
  [--ide IDE]
  [--simulator SIMULATOR]
  [--config COMPONENT_ID.KEY=JSON_SCALAR]...
  [--json]
```

| Input | Requiredness and values | Meaning |
|---|---|---|
| `NAME` | Required; non-empty single path segment | Creates the project at `<working-directory>/<NAME>`. Separators, `.` and `..` are rejected. |
| `--edition` | Required: `arduino` or `esp-idf` | Selects the framework edition. A recognized edition is not evidence that a combination is supported. |
| `--build-integration` | Required: `arduino-cli`, `platformio`, `esp-idf`, or `cmake` | Selects the build workflow. The matrix currently treats Arduino CLI and PlatformIO as unverified candidates, marks native ESP-IDF as upstream in development and not yet `miot`-supported, and rejects generic `cmake` in Phase 1. `esp-idf` means the ESP-IDF-managed project/build workflow (including its CMake use); it is not an alias for arbitrary CMake. |
| `--board` | Required: `BOARD_ID` | Selects the canonical board identifier; it is not an integration-specific target ID. |
| `--sensor` | Repeatable; defaults to none | Adds one sensor component. The supplied order is preserved. |
| `--actuator` | Repeatable; defaults to none | Adds one actuator component. The supplied order is preserved. |
| `--connectivity` | Optional; defaults to `none` | Selects one connectivity component or explicitly selects none; `none` is a reserved literal, not a component ID. |
| `--ide` | Optional: `arduino-ide` or `clion` | Adds an IDE preference; it does not select or change the build integration. |
| `--simulator` | Optional: `wokwi` | Requests a simulator overlay, which is accepted only with verified metadata for the exact selection. |
| `--config` | Repeatable; defaults to no explicit values | Supplies a component configuration value as `COMPONENT_ID.KEY=JSON_SCALAR`. `JSON_SCALAR` is one JSON string, number (including integer), or boolean (not `null`, an array, or an object). The parser splits at the first `=` and the final `.` before it; the catalog schema validates the key and type. |

Component IDs must be unique across sensor, actuator, and connectivity selections. A repeated configuration key for the same component is rejected; configuration values are not echoed in errors. Catalog defaults may satisfy required fields, but the CLI does not invent values. Compatibility, dependencies, resource conflicts, and all other metadata constraints are evaluated before any destination file is written.

### `miot catalog`

```text
miot catalog [--json]
```

Lists catalog entries that are actually available as supported entries in the installed metadata. The JSON form uses the `catalog` result defined below; an empty catalog is a successful result with an empty `components` array.

### `miot doctor`

```text
miot doctor [--project-root PATH] [--json]
```

`--project-root` defaults to the current working directory and identifies the project whose manifest and target are checked. The command reports manifest, target, tool, and train diagnostics separately; it does not install tools, compile, upload, or claim hardware qualification.

### `miot agent sync`

```text
miot agent sync --scope SCOPE [--destination PATH] [--json]
```

`--scope` is required and is one of `junie`, `cursor`, or `github-copilot`. These scopes target `.junie/`, `.cursorrules`, or `.github/copilot-instructions.md`, respectively; the selected pack may contain more than one file under that target. `--destination` is the root under which pack-relative paths are resolved and defaults to the current working directory. The project manifest used for edition/release matching is read from the current working directory, independently of `--destination`.

Synchronization uses a compatible pack available to the installation; this contract does not require network access or an AI service. It creates absent files, updates only files whose recorded managed hash still matches, and reports conflicts instead of overwriting user-authored or changed content. There is no force-overwrite option in this contract. No compatible pack, conflicts, and operational failures are reported as distinct result variants.

### `miot docs`

```text
miot docs [--json]
```

Without `--json`, the command attempts to open the configured canonical documentation URL and prints the URL if browser launch is unavailable. With `--json`, it never launches a browser and returns the URL with `browser_opened: false`. Browser launch failure does not make the command fail.

## JSON output contract

Every leaf command accepts `--json`. For a dispatched command, stdout contains exactly one UTF-8 JSON object followed by a newline, with no prose, progress display, or second document. Stderr is empty for a dispatched typed result, including a failure result. Human-readable output is used when `--json` is omitted.

The envelope is:

```json
{
  "schema_version": 1,
  "command": "init",
  "result": {
    "kind": "generated",
    "written_paths": ["Device/Device.ino"]
  }
}
```

- `schema_version` is the integer `1` for this contract.
- `command` is the canonical command path: `init`, `catalog`, `doctor`, `agent sync`, or `docs`.
- `result.kind` is the required discriminator. Its value identifies exactly one result variant listed below; fields from other variants are not emitted.
- Object key order is not significant. Array ordering is significant where noted. JSON uses standard JSON values only; non-finite numbers are not allowed.
- Optional or unknown values are represented as `null`; collections are always arrays and are empty when there are no entries. Set-valued catalog fields are sorted lexicographically by their serialized string value. `components` is sorted by `id`; path arrays are sorted lexicographically by normalized path; `violations` is sorted by `code` then `selection_paths`; and `diagnostics` is sorted by `check`, `status`, then `message`. `resource_requirements` preserves metadata order.
- Consumers must ignore unknown object properties. Adding optional fields is backward-compatible; changing or removing a field, changing its meaning/type, or adding a new result `kind` requires a new `schema_version`. Consumers must reject an unsupported schema version or result kind rather than guess.

### Result variants

All field names below are exact JSON names. Enum-like values are lowercase `snake_case` strings unless the command input section specifies a literal CLI token.

| Command | `result.kind` | Fields |
|---|---|---|
| `init` | `generated` | `written_paths: string[]` — all written paths relative to the project root. |
| `init` | `compatibility_rejected` | `violations: {code: string, message: string, selection_paths: string[]}[]`. Each violation identifies the rejected selection path(s); `violations` is non-empty. |
| `init` | `destination_conflict_rejected` | `destination_conflicts: string[]` — non-empty paths relative to the project root; no files are written. |
| `init` | `generation_failed` | `diagnostic: {stage: string, message: string, affected_paths: string[], rollback_completed: boolean|null}`. `rollback_completed` is `null` if destination mutation never began. |
| `catalog` | `catalog` | `components: Component[]`, as defined below. |
| `doctor` | `doctor` | `diagnostics: Diagnostic[]`, as defined below. |
| `agent sync` | `applied` | `source: string`, `version: string`, `applied_paths: string[]` (non-empty). |
| `agent sync` | `no_changes` | `source: string`, `version: string`. |
| `agent sync` | `unavailable` | `reason: "no_compatible_pack"`. |
| `agent sync` | `conflicted` | `source: string`, `version: string`, `applied_paths: string[]`, `conflicts: string[]` (non-empty). |
| `agent sync` | `failed` | `diagnostic: {stage: string, message: string, affected_paths: string[]}`. `affected_paths` includes any paths already applied before a write failure. |
| `docs` | `documentation` | `url: string`, `browser_opened: boolean`. |

`compatibility_rejected.violations[].code` is one of `unsupported_selection`, `unsupported_framework_release`, `unknown_component`, `board_profile_not_found`, `build_target_id_not_configured`, `unsatisfied_component_dependency`, `invalid_component_configuration`, `resource_conflict`, `unverified_simulation_scenario`, or `wokwi_board_id_not_configured`. `generation_failed.diagnostic.stage` is one of `metadata_loading`, `planning`, `rendering`, `conflict_check`, `writing`, or `rollback`. `agent sync` failure stages are `pack_lookup`, `state_read`, `planning`, or `writing`.

`Component` has the following shape:

```json
{
  "id": "component-id",
  "name": "Display name",
  "kind": "sensor",
  "framework_release": "release-id",
  "generation_binding": {
    "component_template_id": "template-id",
    "framework_api_reference": {"source": "...", "version": "...", "reference": "..."}
  },
  "evidence": {"source": "...", "version": "...", "reference": "..."},
  "supported_editions": ["arduino"],
  "supported_build_integrations": ["arduino_cli"],
  "supported_board_ids": ["board-id"],
  "dependencies": [],
  "configuration_schema": {
    "sample_period_ms": {"value_type": "integer", "required": true, "default_value": null}
  },
  "resource_requirements": [
    {"resource": "pin", "value": {"kind": "fixed", "value": "GPIO4"}}
  ]
}
```

`kind` is `sensor`, `actuator`, or `connectivity`. `value_type` is `string`, `integer`, `number`, or `boolean`; `default_value: null` means that no default is declared, and `null` is not a valid configured scalar in schema version 1. A resource `value` is either `{ "kind": "fixed", "value": "..." }` or `{ "kind": "configuration", "key": "..." }`. Evidence references are metadata provenance, not claims that a project was built or hardware-qualified.

In catalog arrays, edition values are `arduino` or `esp_idf`; build-integration values are `arduino_cli`, `platformio`, `esp_idf`, or `cmake`. These are serialized metadata identifiers, not support claims. The upstream framework roadmap's native ESP-IDF component work does not by itself establish `miot` support or a released framework version for that integration.

`Diagnostic` has this shape:

```json
{
  "check": "arduino_cli",
  "requirement": "required",
  "status": "unavailable",
  "message": "arduino-cli was not found; install it using its documented method."
}
```

`check` uses the documented check identifier (`project_manifest`, `target_selection`, `arduino_cli`, `platformio_cli`, `esp_idf_cli`, `wokwi_cli`, or `ecosystem_train`); `requirement` is `required`, `optional`, or `informational`; `status` is `pass`, `fail`, or `unavailable`. A required `fail` or `unavailable` diagnostic makes `doctor` exit non-zero; optional and informational diagnostics do not.

### Input errors and output channels

Malformed syntax, missing required values, unknown options/tokens, invalid scalar JSON, invalid configuration keys/types, or a missing release-source mapping fail before handler dispatch with exit code `2`. These errors have no typed command result: stdout is empty and a human-readable diagnostic is written to stderr, even when `--json` was present. A dispatched operation failure is instead represented in the command's JSON `result` and has no duplicate stderr diagnostic. Error messages must not reveal credentials or sensitive configuration values.

## Exit codes

| Exit code | Meaning |
|---:|---|
| `0` | Successful operation. This includes `catalog`, `docs` when the browser cannot be launched, and `doctor` when no required diagnostic is `fail` or `unavailable`. |
| `1` | A dispatched operation was rejected or failed: `init` compatibility/destination rejection or generation failure; `doctor` has a required failing/unavailable diagnostic; or `agent sync` is unavailable, conflicted, or failed. |
| `2` | Command-line parsing, request mapping, or CLI configuration failed before dispatch. |

## Contract examples

An incompatible but syntactically valid selection is an operation result, not a usage error:

```json
{"schema_version":1,"command":"init","result":{"kind":"compatibility_rejected","violations":[{"code":"unsupported_selection","message":"The selected integration and board are not verified for this edition and release.","selection_paths":["build_integration","board"]}]}}
```

A doctor result can carry both passing and unavailable checks; its exit code is `1` only if a required diagnostic fails or is unavailable:

```json
{"schema_version":1,"command":"doctor","result":{"kind":"doctor","diagnostics":[{"check":"project_manifest","requirement":"required","status":"pass","message":"Project manifest is valid."},{"check":"arduino_cli","requirement":"required","status":"unavailable","message":"arduino-cli was not found."}]}}
```