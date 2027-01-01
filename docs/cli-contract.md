# CLI and JSON Contract

> **Status:** The CLI foundation, `miot catalog`, fail-closed `miot init` validation, and one exact generated project selection are implemented. Only Arduino `v2.1.0` + `arduino-cli` + DOIT ESP32 DEVKIT V1 + `actuator.status_indicator_led` is supported; other selections are rejected. `doctor`, `agent sync`, and `docs` remain planned, and there is no supported CLI release. Product behavior remains governed by the [user stories](user-stories.md), and supported project combinations by the [compatibility matrix](compatibility-matrix.md).

This document defines command syntax, input rules, process exit codes, and the stable JSON result shape. It does not generalize support beyond the exact status-indicator selection above. A recognized option value can still be rejected by compatibility validation; the bundled catalog contains only the component entry participating in that exact verified selection. Synthetic writer fixtures remain distinct from the reviewable positive generated-project fixture.

## Invocation rules

- The command name comes first. `--json` is an option on each leaf command and is written after that command, for example `miot catalog --json`; `miot --json catalog` is not part of this contract.
- The root-level `--version` (or `-V`) option prints the installed `modest-iot-cli` distribution version and exits successfully without dispatching a command.
- Options may appear in any order after the leaf command. Repeating a scalar option, supplying an unknown option, or supplying an unknown enum token is an input error; the CLI does not silently choose or substitute a value.
- Required input is never prompted for. Missing values and malformed input fail before the operation runs.
- `PATH` values use the host operating system's path syntax. Paths returned in JSON are normalized relative to the command's project or destination root and use `/` separators.
- Framework releases are not selected with a CLI option. For `miot init`, the installed distribution supplies a `framework-releases.json` configuration resource with an explicit release mapping for each edition it offers; a missing mapping is a configuration/input error, never an implicit “latest” release. The resource has this shape:

  ```json
  {
    "schema_version": 1,
    "releases": {
      "arduino": "v2.1.0"
    }
  }
  ```

  `schema_version` must be the integer `1`. `releases` is a mapping from metadata edition identifiers (`arduino` and, when offered, `esp_idf`) to non-empty identifiers of exact released framework versions; the CLI token `esp-idf` maps to the metadata key `esp_idf`. An edition is offered only when the distribution has an exact released framework version to map. In the current Phase 1 baseline, the distribution maps `arduino` to `v2.1.0` and does not offer `esp_idf`: upstream ESP-IDF component support is in development and has no released framework version. Therefore, `--edition esp-idf` fails before compatibility validation with a configuration error (exit code `2`) because its release mapping is absent; the distribution must not map it to a roadmap state, guessed identifier, or moving `latest` alias. If a future distribution offers `esp_idf`, it must map it to an exact released framework version. The same configuration-error outcome applies when any requested edition has no entry or the resource is missing or invalid. The CLI does not infer a release from the edition or accept a release override. A resolved identifier is used unchanged for all release-scoped metadata lookups and is persisted in the generated project manifest. This release-resolution failure is distinct from compatibility rejection: only after a release is resolved can compatibility validation reject a recognized selection as unsupported.
- Component IDs and board IDs are opaque catalog identifiers. Their existence and compatibility are checked against versioned metadata, not inferred from their spelling. Component IDs are non-empty and must not contain `=`; `=` is reserved as the `--config` value delimiter. Component IDs may contain `.` because configuration keys may not.
- `-h` and `--help` display help and exit `0`; they do not dispatch a command and do not produce a JSON result.

## Command syntax

Help is available without the arguments required to run an operation:

```text
miot [-h | --help] [--version | -V]
miot init [-h | --help]
miot catalog [-h | --help]
miot doctor [-h | --help]
miot agent [-h | --help]
miot agent sync [-h | --help]
miot docs [-h | --help]
```

`miot init` validates all selections before writing. It generates a project only for the exact evidence-backed Arduino CLI status-indicator selection; every other selection remains unsupported or unverified and is rejected without creating files. See the [compatibility evidence](compatibility-evidence/arduino-cli-esp32-devkit-v1-v2.1.0.md).

```text
miot init status-indicator --edition arduino --build-integration arduino-cli \
  --board board.esp32-devkit-v1 --actuator actuator.status_indicator_led
```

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
| `NAME` | Required; non-empty single path segment | Requests a project at `<working-directory>/<NAME>`. Separators, `.` and `..` are rejected. Files are created only after the complete selection passes compatibility and a matching reviewed template is available. |
| `--edition` | Required: `arduino` or `esp-idf` | Selects the framework edition. A recognized edition is not evidence that a combination is supported. |
| `--build-integration` | Required: `arduino-cli`, `platformio`, `esp-idf`, or `cmake` | Selects the build workflow. Only the exact status-indicator Arduino CLI selection in the matrix is supported; other Arduino CLI and PlatformIO selections are unverified, native ESP-IDF is upstream in development, and generic `cmake` is rejected in Phase 1. `esp-idf` means the ESP-IDF-managed project/build workflow (including its CMake use); it is not an alias for arbitrary CMake. |
| `--board` | Required: `BOARD_ID` | Selects the canonical board identifier; it is not an integration-specific target ID. |
| `--sensor` | Repeatable; defaults to none | Adds one sensor component. The supplied order is preserved. |
| `--actuator` | Repeatable; defaults to none | Adds one actuator component. The supplied order is preserved. |
| `--connectivity` | Optional; defaults to `none` | Selects one connectivity component or explicitly selects none; `none` is a reserved literal, not a component ID. |
| `--ide` | Optional: `arduino-ide` or `clion` | Adds an IDE preference; it does not select or change the build integration. No IDE workflow is currently verified, so requests specifying either value are rejected before project files are written. |
| `--simulator` | Optional: `wokwi` | Requests a simulator overlay, which is rejected unless a verified scenario exists for the exact selection; no scenario is currently available. |
| `--config` | Repeatable; defaults to no explicit values | Supplies a component configuration value as `COMPONENT_ID.KEY=JSON_SCALAR`. `JSON_SCALAR` is one JSON string, number (including integer), or boolean (not `null`, an array, or an object). The parser splits at the first `=` and the final `.` before it; component ID and key must be non-empty, component IDs must not contain `=`, and configuration keys must not contain `.`, so dotted component IDs remain unambiguous. The current implementation parses valid scalar assignments but rejects them as `invalid_component_configuration` until typed catalog validation is implemented. |

Component IDs must be unique across sensor, actuator, and connectivity selections. A repeated selected ID or repeated configuration key for the same component is a malformed request and fails before project writes. Invalid `--config` syntax or a non-scalar/invalid JSON value is likewise an input error. For the completed contract, `unknown_component` applies only when an explicitly selected component is absent from the catalog, and `invalid_component_configuration` applies to unselected references, undeclared keys, or values with the wrong catalog-declared type. The current implementation rejects any syntactically valid configuration as `invalid_component_configuration` because typed metadata validation belongs to the later compatibility-expansion work. Configuration values are not echoed in errors. Catalog defaults may satisfy required fields, but the CLI does not invent values. Compatibility, dependencies, resource conflicts, and all other metadata constraints are evaluated before any destination file is written.

### `miot catalog`

```text
miot catalog [--json]
```

Lists catalog entries that are actually available as supported entries in the installed metadata. The JSON form uses the `catalog` result defined below; currently it lists only `actuator.status_indicator_led`. An empty catalog remains a successful result with an empty `components` array if no evidence-backed entries are bundled.

### `miot doctor`

```text
miot doctor [--project-root PATH] [--json]
```

`--project-root` defaults to the current working directory and identifies the project whose manifest and target are checked. The command reports manifest, target, tool, and train diagnostics separately; it does not install tools, compile, upload, or claim hardware qualification.

### `miot agent sync`

```text
miot agent sync --scope SCOPE [--destination PATH] [--json]
```

`--scope` is required and is one of `junie`, `cursor`, or `github-copilot`. These scopes target `.junie/`, `.cursorrules`, or `.github/copilot-instructions.md`, respectively. A `junie` pack must contain one or more files whose resolved paths are beneath `.junie/`. A `cursor` or `github-copilot` pack must contain exactly one file, resolved to `.cursorrules` or `.github/copilot-instructions.md`, respectively; those targets are files, not directories. A pack whose file count does not satisfy the requested scope is not compatible. `--destination` is the root under which pack-relative paths are resolved and defaults to the current working directory. The project manifest used for edition/release matching is read from the current working directory, independently of `--destination`.

The canonical manifest is `miot-project.json` at the project root. `miot doctor --project-root PATH` reads `PATH/miot-project.json`; `miot agent sync` reads `./miot-project.json` from the current working directory. The schema-v1 document is:

```json
{
  "schema_version": 1,
  "framework_edition": "arduino",
  "framework_release": "v2.1.0",
  "ecosystem_train": null,
  "build_integration": "arduino_cli",
  "board_id": "board-id",
  "simulator": null
}
```

All listed properties are required. `schema_version` is the integer `1`; every other property is either a non-empty string of the indicated identifier/version or `null` when that fact is not declared. `framework_edition` is `arduino` or `esp_idf`; `build_integration` is `arduino_cli`, `platformio`, `esp_idf`, or `cmake`; `simulator` is `wokwi` or `null`. `framework_release`, `ecosystem_train`, and `board_id` are opaque non-empty strings when non-null. Unknown properties are ignored in schema version 1; a missing required property, wrong type, unsupported schema version, or invalid enum value makes the manifest invalid. A generated project manifest must contain non-null `framework_edition`, `framework_release`, `build_integration`, and `board_id` values matching the validated selection; `ecosystem_train` and `simulator` may be `null` when not selected or declared.

For a readable, valid manifest, a pack's non-null `framework_edition` or `framework_release` constraint must exactly match the corresponding manifest value; an unconstrained dimension matches any value. If either dimension is `null` in an otherwise valid manifest, a pack may constrain only the dimension that is non-null, and that constraint must match exactly. If the manifest is missing, invalid, or unreadable, neither dimension is available and only packs unconstrained on both edition and release are eligible. No value is inferred from the other dimension and no newest-pack fallback is used; if no pack meets these rules and the requested scope's file-count requirements, the result is `unavailable` with reason `no_compatible_pack`.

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
- Every property required by a result or object shape below is emitted. `null` is used only for fields explicitly declared nullable; an empty collection means the value is known and has no entries, not that it is unknown. Collections are arrays in JSON. Set-valued catalog fields are sorted lexicographically by their serialized string value. `components` is sorted by `id` then `framework_release`; each `(id, framework_release)` pair occurs at most once in a result. Path arrays are sorted lexicographically by normalized path; `violations` is sorted by `code` then `selection_paths`; and `diagnostics` is sorted by `check`, `status`, then `message`. `resource_requirements` preserves metadata order.
- Consumers must ignore unknown object properties. Adding optional fields is backward-compatible; changing or removing a field, changing its meaning/type, or adding a new result `kind` requires a new `schema_version`. Consumers must reject an unsupported schema version or result kind rather than guess.

### Result variants

All field names below are exact JSON names. Enum-like values are lowercase `snake_case` strings unless the command input section specifies a literal CLI token.

| Command | `result.kind` | Fields |
|---|---|---|
| `init` | `generated` | `written_paths: string[]` — all written paths relative to the project root. |
| `init` | `compatibility_rejected` | `violations: {code: string, message: string, selection_paths: string[]}[]`. Each violation identifies the rejected selection path(s); `violations` is non-empty. |
| `init` | `destination_conflict_rejected` | `destination_conflicts: string[]` — non-empty paths relative to the project root; `.` denotes an existing empty root; no files are written. |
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

All properties in the `Component` example are required and non-null, except `configuration_schema` entries' `default_value`, which is required but nullable. An omitted required property or a `null` in any other `Component` field is invalid; unknown metadata must not be represented as an empty collection. If required catalog metadata is unknown, the entry is not eligible to be emitted as a complete schema-v1 `Component`.

| Property | Schema-v1 contract |
|---|---|
| `id`, `name`, `framework_release` | Non-empty strings. `id` and `framework_release` are stable catalog identifiers; `name` is the display name. Component IDs must not contain `=`; periods are permitted in IDs. |
| `kind` | One of `sensor`, `actuator`, or `connectivity`. |
| `generation_binding` | Object with required `component_template_id: string` and `framework_api_reference: MetadataReference`. |
| `evidence` | Required `MetadataReference`. |
| `supported_editions` | Array of unique edition identifiers. An empty array means no edition is supported. |
| `supported_build_integrations` | Array of unique build-integration identifiers. An empty array means no integration is supported. |
| `supported_board_ids` | Array of unique board identifier strings. An empty array means no board is supported. |
| `dependencies` | Array of unique component ID strings required alongside this component; an empty array means there are no component dependencies. |
| `configuration_schema` | Object keyed by non-empty configuration keys that do not contain `.`. Each value has required `value_type`, `required`, and `default_value` properties as defined below; an empty object means no configurable fields. |
| `resource_requirements` | Array of resource requirement objects as defined below; an empty array means no declared resource requirements. |

`MetadataReference` is an object with required, non-empty string properties `source`, `version`, and `reference`. `generation_binding.component_template_id` is a non-empty string. Each configuration field's `value_type` is `string`, `integer`, `number`, or `boolean`; `required` is a boolean; and `default_value` is either `null` (no default declared) or a scalar matching `value_type`. A `null` is not a valid configured scalar in schema version 1. Each resource requirement has required `resource: string` and `value`; `value` is either `{ "kind": "fixed", "value": "..." }` or `{ "kind": "configuration", "key": "..." }`, with string values/keys; a configuration `key` must identify a declared `configuration_schema` entry and follow the same non-empty, no-period rule. Evidence references are metadata provenance, not claims that a project was built or hardware-qualified.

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

Malformed syntax, missing required values, unknown options/tokens, malformed `--config` syntax, invalid or non-scalar configuration JSON, duplicate selected component IDs, duplicate configuration keys, or a missing release-source mapping fail before handler dispatch with exit code `2`. These errors have no typed command result: stdout is empty and a human-readable diagnostic is written to stderr, even when `--json` was present. Catalog-dependent failures are dispatched `init` compatibility rejections with exit code `1`: `unknown_component` applies only to explicitly selected IDs absent from the catalog; `invalid_component_configuration` applies to unselected `--config` references, undeclared keys, and values that do not match the declared type. A `--config` reference to an unselected ID does not also produce `unknown_component`. A dispatched operation failure is represented in the command's JSON `result` and has no duplicate stderr diagnostic. Error messages must not reveal credentials or sensitive configuration values.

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