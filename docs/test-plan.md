# Test Plan

> **Status:** This plan covers both implemented behavior and future `miot` capabilities. The repository has an installable CLI, a pytest suite configured in `pyproject.toml`, and a GitHub Actions workflow that runs the suite on Python 3.12 and 3.14. One exact Arduino CLI target is supported by the evidence below; all broader target-support claims remain gated. The runtime baseline is Python 3.12+, with Typer at the CLI boundary and Jinja2 for templates.

This plan describes how implementation will be validated against the [user stories](user-stories.md), [CLI and JSON contract](cli-contract.md), and [compatibility matrix](compatibility-matrix.md). It does not generalize the exact evidence-backed status-indicator selection to other releases, boards, integrations, components, simulator scenarios, or generated projects.

## Planned test levels

Use the narrowest level that proves the contract, then add higher-level coverage where behavior crosses a boundary:

| Level | Scope and intended checks |
|---|---|
| Unit | Pure request mapping, release resolution, metadata and manifest validation, compatibility decisions, configuration/dependency/resource rules, doctor check selection, and guidance-pack matching. Keep these tests independent of the CLI process and real external tools. |
| CLI | Exercise the Typer command boundary for implemented help, catalog, and `init` validation/generation plus future commands; cover parsing, pre-dispatch input errors, dispatched results, JSON schema/version, stdout/stderr separation, and exit-code mapping. Use the CLI test runner rather than invoking a packaged executable unless validating a release artifact. |
| Contract and fixture | Validate catalog, manifest, guidance-pack, and JSON payloads against their documented schemas; verify deterministic ordering and generated-file expectations from reviewed fixtures. Treat fixture changes as contract changes that require review. |
| Static analysis and formatting | Run `python -m ruff check .` and `python -m ruff format --check .` in CI to catch lint and formatting regressions. |
| Static source documentation | Run the pytest AST check over `src/modest_iot_cli/` and require non-empty docstrings for every package module, class, and synchronous or asynchronous function/method. Review docstring accuracy and completeness for parameters, return values, exceptions, and side effects where applicable. |
| Temporary-filesystem integration | Use isolated temporary directories to verify writer mechanics, destination conflicts, no writes on rejected requests, rollback/failure outcomes, and guidance ownership/hash updates without touching a developer project. The exact status-indicator layout has a reviewed positive fixture; other generated layouts remain gated on evidence and templates. |
| Packaging and platform release | Build and install the actual distribution artifact and run smoke checks on each native operating system or installation channel that the release claims to support. Add these checks only when such a channel/platform claim is made; they are not substitutes for behavioral tests. |

Install the package and test dependencies with `python -m pip install -e ".[test]"`, then run the suite with `python -m pytest`. CI checks the minimum Python version and the current latest supported version; update the workflow matrix when the supported Python range changes.

## Fixture and evidence policy

- **Synthetic request and release fixtures:** Build small, explicit request, release-map, catalog, board-profile, and compatibility-evidence inputs for isolated mapping and rule tests. Include malformed, missing, unsupported, duplicate, and conflicting cases. Synthetic fixtures prove rule behavior only; they do not prove a real target is supported.
- **Metadata and manifest fixtures:** Keep schema-valid and schema-invalid catalog and `miot-project.json` examples, including exact enum/nullability boundaries, versioned component definitions, dependencies, configuration schemas, resource requirements, and evidence references. A fixture labeled as a valid example is not support evidence unless separately reviewed for that exact target.
- **Guidance fixtures:** Cover each supported scope shape, pack provenance/version, compatible and ambiguous lookup, no-match cases, initial file creation, unchanged managed files, modified/user-owned conflicts, and write failures with affected paths.
- **Doctor fixtures:** Supply fake manifest-reader outcomes and deterministic probe/check results for required, optional, irrelevant, unavailable, and failing checks. Unit and CLI tests must not depend on installed toolchains or connected hardware.
- **Generated-project fixtures:** Use isolated temporary destinations and expected file trees for layout, rendering, collision, and rollback behavior. The status-indicator snapshot at `tests/fixtures/generated/arduino_cli_esp32_devkit_v1_status_indicator/` is the positive fixture for the exact release, board, integration, component, and template documented in the [compatibility evidence](compatibility-evidence/arduino-cli-esp32-devkit-v1-v2.1.0.md); synthetic files remain writer-mechanics tests only.
- **External validation evidence:** Keep metadata eligibility, toolchain compilation, simulator execution, physical-hardware behavior, and electrical safety as distinct claims with distinct evidence. Passing metadata or generated-file tests does not establish that the toolchain builds, the simulator runs, hardware behaves correctly, or a design is electrically safe.

Only the exact selection documented in the compatibility evidence is a positive support case. Other candidate combinations should be covered by rejection behavior or isolated synthetic rules—not presented as positive support tests. The compatibility matrix remains the authority for current support status.

## Acceptance-criterion traceability

`AC-n` numbers below follow the criterion order in each user story. Keep these references aligned with [user-stories.md](user-stories.md) when criteria are edited. The exact status-indicator target has a reviewed fixture and build evidence; all other target-specific rows remain gated on equivalent evidence.

### Cross-cutting CLI and data-contract cases

| Contract case | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| Help and dispatch | Root, group, and leaf help forms exit successfully without dispatch or a JSON result, including when operation arguments are otherwise required. | CLI | Invocation matrix from the help syntax in `cli-contract.md`; spy handler confirms no dispatch. |
| Root version option | Both `miot --version` and `miot -V` exit successfully, report the installed CLI version, and do not dispatch a command or emit a JSON result. | CLI; packaging release check | Invoke both aliases through the CLI test runner and from each built distribution; compare output to the installed package version and verify no command result is emitted. |
| Input boundary | Unknown/repeated scalar options, malformed `--config`, duplicate selected IDs/keys, and invalid scalar JSON fail before dispatch; catalog-dependent invalid configuration remains a typed dispatched rejection. | Unit; CLI | Valid/invalid parser cases, dotted component IDs, reserved delimiters, and catalog schema fixtures; assert the distinct exit/output channels. |
| Release resolution | Release-resource schema and requested-edition lookup are deterministic; the Phase 1 Arduino mapping is exact and absent ESP-IDF mapping is a pre-dispatch configuration error, not a support decision or inferred `latest`. | Unit; CLI; contract/fixture | Valid, missing, malformed, unknown-edition, and absent-edition release-resource fixtures based on the CLI contract. |
| Project manifest | Schema-v1 required fields, enums, nullability, unknown-property handling, and canonical `miot-project.json` read roots are consistent for doctor, sync, and generated output. | Contract/fixture; CLI | Valid, invalid, missing, and unreadable manifest fixtures for project-root and current-working-directory cases. |
| JSON result contract | Every command result variant has the required `kind` and fields, stable array ordering, and correct empty-versus-null semantics; JSON is one clean envelope. | Contract/fixture; CLI | Schema-v1 examples for all command/result variants, including catalog/diagnostic ordering and generated path arrays. |
| Output and status contract | Dispatched JSON results use stdout with no duplicate stderr diagnostic; pre-dispatch errors use stderr with empty stdout; status matches the documented success/rejection/failure mapping. | CLI | Captured stdout/stderr and status for help, input errors, each result class, and required/unavailable doctor outcomes. |

### US-01 — Define a supported project request

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-01 AC-1 | Missing target-required input is identified, operation does not wait for input, and no project is created. | CLI; temporary-filesystem integration | Typer CLI test input omitting each required option in turn; empty destination directory. |
| US-01 AC-2 | An out-of-contract option value is identified and is never silently substituted. | CLI | Invalid enum-token and unknown-option invocations; assert input-error status and stderr behavior. |
| US-01 AC-3 | A complete recognized selection is accepted only with verified support evidence for the selected release and full selection. | Unit; contract/fixture; release gate | The status-indicator selection is the positive case; synthetic policy inputs test other decision mechanics only. |
| US-01 AC-4 | Recognized but incompatible combinations return the incompatible dimensions and leave no partial project. | Unit; CLI; temporary-filesystem integration | Unsupported-combination metadata and an empty temporary destination; assert rejection result and no writes. |
| US-01 AC-5 | Candidate rows are not represented as supported until generated output is validated for that exact release, board, and integration. | Documentation/release gate | Compatibility-matrix review plus the exact status-indicator generated-output and compilation evidence; every other candidate remains unverified. |

### US-02 — Generate a project from a validated request

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-02 AC-1 | `connectivity=none` produces no connectivity driver or connectivity configuration. | Temporary-filesystem integration | Reviewed positive target fixture when available, with connectivity explicitly absent; inspect generated tree and contents. |
| US-02 AC-2 | Each claimed layout has the required Arduino sketch or PlatformIO manifest/source, a manifest recording edition/integration/board, and separate device/connectivity roles. | Contract/fixture; temporary-filesystem integration | The golden Arduino CLI status-indicator project verifies its sketch and manifest; other layout claims require their own exact evidence-backed fixtures. |
| US-02 AC-3 | Generated code uses only release- and target-verified CQRS, scheduler, heap, and public API patterns that apply. | Contract/fixture; release gate | The generated sketch is reviewed against the upstream `v2.1.0` status-indicator example; do not infer other component APIs from it. |
| US-02 AC-4 | Destination collisions follow policy, preserve user-owned files, and rejected requests leave no partial project. | Temporary-filesystem integration | Temporary destination with existing user files and collision variants; assert retained bytes and staged/rollback outcomes. |
| US-02 AC-5 | Generated verification metadata does not claim build or hardware qualification when neither occurred. | Contract/fixture; temporary-filesystem integration | Generated manifest/output fixture without build or hardware evidence; assert absence of unsupported qualification claims. |
| US-02 AC-6 | Verified Wokwi output references expected build products and selected board/components; unverified simulator scenarios and IDE overlays are rejected without project writes. | Contract/fixture; temporary-filesystem integration | Evidence-backed scenario/build-output fixture for positive files; unverified simulator and IDE options with an empty temporary destination. |

### US-03 — Select device components

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-03 AC-1 | Catalog listing contains only supported entries and exposes their verified configuration and compatibility facts. | Contract/fixture; CLI | Versioned catalog fixture with eligible and ineligible entries; human-output assertions. |
| US-03 AC-2 | `catalog --json` represents the same catalog in schema version 1 without prose and with deterministic collection ordering. | CLI; contract/fixture | Catalog result fixtures including empty and populated catalogs; capture stdout/stderr and parse JSON. |
| US-03 AC-3 | Unknown or non-applicable metadata is not invented or presented as a constraint. | Contract/fixture; CLI | Catalog fixtures with omitted/unknown versus known-empty fields; assert schema validation and emitted values. |
| US-03 AC-4 | Generated device configuration preserves sensor/actuator roles and keeps connectivity separate while applying declared constraints. | Temporary-filesystem integration | Mixed sensor, actuator, and connectivity catalog fixture plus expected generated tree; positive target use requires reviewed evidence. |
| US-03 AC-5 | Unknown or unavailable selected components are rejected before any project file is written. | Unit; CLI; temporary-filesystem integration | Missing-ID and known-but-ineligible component metadata fixtures; empty temporary destination. |
| US-03 AC-6 | Declared edition/integration/board/configuration constraints are applied without guessing missing values. | Contract/fixture; temporary-filesystem integration | Complete component schema and target fixture; test configured values, catalog defaults, and absent required values separately. |

### US-04 — Catch configuration conflicts

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-04 AC-1 | Conflicting fixed or configured pin, bus, address, or other declared resources identify the selections and resource. | Unit | Synthetic component requirements, including configuration-backed assignments and a known conflict. |
| US-04 AC-2 | Conflict diagnostics explain an actionable correction and no partial project is generated. | CLI; temporary-filesystem integration | Conflict fixture and temporary destination; assert diagnostic fields and unchanged destination. |
| US-04 AC-3 | Passing metadata checks are limited to declared constraints and make no electrical-safety or hardware-test claim. | Contract/fixture; documentation review | Non-conflicting metadata fixture and output wording review; no physical-hardware evidence is inferred. |
| US-04 AC-4 | Missing metadata constraints are treated as unknown, not as proof that an unmodeled conflict is absent. | Unit; contract/fixture | Component fixture with an omitted/unmodeled resource constraint; assert no unsupported “safe” or comprehensive-pass claim. |

### US-05 — Keep using my preferred build tool

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-05 AC-1 | Documentation lists only established supported targets and versions after implementation and validation. | Documentation/release gate | Review published support documentation against the compatibility matrix and exact evidence bundle. |
| US-05 AC-2 | Build/upload/debug workflows remain with the selected ecosystem tool; `miot` does not claim to replace it. | Documentation review; target release check | User-facing docs and generated project opened/built with the selected tool only after its target support gate passes. |
| US-05 AC-3 | Unsupported tool or target selections are identified and are not accepted as supported. | Unit; CLI | Unsupported integration/edition/board fixtures, including generic CMake under the Phase 1 baseline. |
| US-05 AC-4 | A PlatformIO project opened in CLion keeps `platformio.ini` as build input and requires no CLion-owned generated state. | Contract/fixture; target release check | Evidence-backed PlatformIO generated tree and documented CLion/PlatformIO environment; assert no extra CLion project state. |
| US-05 AC-5 | Native CMake is rejected unless explicitly supported; `CMakeLists.txt` is a build manifest and `CMakeFiles/` is never scaffolded. | Unit; CLI; temporary-filesystem integration | Phase 1 CMake rejection fixture and temporary destination; any future positive case requires an explicit matrix change and evidence. |

### US-06 — Use the CLI in automation

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-06 AC-1 | Missing required values fail non-interactively and do not leave partial output. | CLI; temporary-filesystem integration | Missing-argument invocations with a bounded test timeout and an empty temporary destination. |
| US-06 AC-2 | Requested JSON is schema-conforming and contains no human prose; channel behavior matches the CLI contract. | CLI; contract/fixture | Schema-v1 result fixtures for each command/result variant; capture stdout and stderr independently. |
| US-06 AC-3 | Unknown options, invalid values, and incompatible combinations fail without applying the operation. | CLI; temporary-filesystem integration | Parsing-error and dispatched-rejection fixtures; temporary destination snapshots before and after. |
| US-06 AC-4 | Process status agrees with the typed success, rejection, or failure result. | CLI; contract/fixture | Table-driven schema-v1 variants and the CLI contract's exit-code mapping, including doctor required/unavailable diagnostics. |
| US-06 AC-5 | Diagnostics do not reveal credentials or sensitive configuration values. | CLI | Secret-like sentinel values in invalid configuration/error fixtures; assert sentinels occur in neither stdout nor stderr. |

### US-07 — Keep AI-assisted context aligned

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-07 AC-1 | Sync applies only the selected compatible scope and follows create/update/conflict rules. | Unit; temporary-filesystem integration | Junie multi-file and Cursor/Copilot single-file pack fixtures; isolated destination per scope. |
| US-07 AC-2 | User-authored, modified, and unrecognized files are preserved and reported as conflicts. | Temporary-filesystem integration | Destination fixtures with absent, matching-hash, changed-managed, and unmanaged files; compare bytes and conflict paths. |
| US-07 AC-3 | Edition/release-constrained packs match declared project metadata exactly; no unrelated or newest-pack fallback occurs. | Unit; contract/fixture | Valid, partial, missing, invalid, and unreadable manifest fixtures plus matching, constrained, and ambiguous packs. |
| US-07 AC-4 | Applied results record non-empty pack source and version provenance. | Temporary-filesystem integration; CLI | Successful pack application fixture; inspect ownership state and schema-v1 result. |
| US-07 AC-5 | Network or AI-service use is explicit; local synchronization succeeds without silently invoking either. | Documentation review; integration | CLI contract/docs review and offline run using a locally available pack fixture with network access disabled. |

### US-08 — Maintain the component catalog

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-08 AC-1 | Metadata format, ownership, and compatibility rules are documented when adopted. | Documentation/review gate | Review the versioned catalog schema, ownership guidance, and compatibility-metadata contract together. |
| US-08 AC-2 | Catalog changes are reviewable independently from generated output and include validation or generation tests. | Maintainer review gate; contract/fixture | A catalog-change review containing isolated metadata diff and relevant schema/validation or golden-output tests. |
| US-08 AC-3 | Unverified API symbols/features are neither invented in metadata/generated code nor claimed as supported. | Contract/fixture; release gate | Metadata with missing/unsupported evidence and generated-source review against verified release references. |

### US-09 — Diagnose the local development environment

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-09 AC-1 | Doctor selects target-relevant checks and classifies required, optional, and irrelevant tools, including applicable Wokwi CLI. | Unit; CLI | Manifest fixtures across integrations/boards/simulator choices and deterministic fake probe results for `pio`, `idf.py`, `arduino-cli`, and Wokwi CLI. |
| US-09 AC-2 | Missing or unsupported integration/board produces an explicit diagnostic rather than an inferred target/toolchain. | Unit; CLI | Missing, invalid, unsupported manifest and target fixtures; assert diagnostic identity and requiredness. |
| US-09 AC-3 | Manifest validity and Ecosystem Train compatibility are reported separately from build, upload, and hardware checks. | Contract/fixture; CLI | Manifest/train diagnostic fixtures and fake probes; assert distinct check identifiers and no compile/upload claim. |
| US-09 AC-4 | Train `2027.1` is judged from authoritative version/support data, or is reported unavailable when that data is absent. | Unit; CLI | Fake authoritative train source with supported, unsupported, and unavailable outcomes; do not infer from framework release. |
| US-09 AC-5 | Missing required tools or failed checks include observed condition and next step without installing or modifying tools. | CLI; temporary-filesystem integration | Fake probe outcomes and temporary project snapshot; assert diagnostics and unchanged project/tool state. |

### US-10 — Find canonical Modest IoT documentation

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-10 AC-1 | Normal invocation opens the configured URL when possible and prints it as fallback when browser launch fails. | CLI | Canonical URL fixture and injected browser adapter outcomes for success and failure. |
| US-10 AC-2 | JSON invocation emits the exact canonical URL and does not launch a browser. | CLI; contract/fixture | URL fixture and spy browser adapter; assert `browser_opened: false` and clean schema-v1 stdout. |
| US-10 AC-3 | All operations use the central documentation URL and the canonical destination remains documented when it changes. | Unit; documentation review | Shared URL configuration fixture, references/call sites, and documentation link check. |

### US-11 — Install the CLI across operating systems (release gate)

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-11 AC-1 | Built package metadata exposes the `miot` entry point and declares supported Python/runtime dependencies. | Packaging release check | Built distribution artifact; inspect entry-point metadata, `Requires-Python`, and runtime dependency metadata. |
| US-11 AC-2 | Published isolated-installer documentation covers installation, update, and removal. | Documentation/release gate | Release documentation for the supported `pipx` or `uv tool` channel; verify instructions against the actual artifact. |
| US-11 AC-3 | Every claimed Windows/macOS/Linux target installs and invokes the release successfully. | Native OS release check | Native runner or equivalent release environment per claimed OS, isolated install environment, and built release artifact. |
| US-11 AC-4 | Command-path guidance does not imply that `miot` installs or replaces platform build tools. | Documentation review | Installation/troubleshooting docs reviewed against the separation of CLI and ecosystem toolchains. |

### US-12 — Install the CLI with Homebrew (release gate)

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-12 AC-1 | Homebrew is described as supplementary for supported macOS/Linux environments, not as the native Windows route. | Documentation/release gate | Formula support policy and installation matrix review; Windows row must point to the Python package route. |
| US-12 AC-2 | The formula installs the same published Python CLI release, not a separate implementation. | Packaging/release check | Formula source pinned to the release package/version and artifact identity; installed command metadata comparison. |
| US-12 AC-3 | Formula installation, invocation, and upgrade pass on each environment for which Homebrew support is claimed. | Native OS release check | Native macOS/Linux runner for each claimed environment, formula, prior/current release, and smoke invocation. |
| US-12 AC-4 | Windows distribution guidance identifies the Python package and labels WSL instructions explicitly. | Documentation review | Cross-platform installation documentation review, including native Windows and any WSL section. |

### US-13 — Run the CLI without installing Python (deferred)

| Criterion | Planned assertion | Level | Fixture or environment |
|---|---|---|---|
| US-13 AC-1 | Standalone executables remain deferred until demand and maintenance capacity justify the channel. | Deferred roadmap review; no behavior test | Product/release planning decision; keep standalone artifacts out of current release claims. |
| US-13 AC-2 | If released, each standalone OS/architecture artifact is built and tested on its native runner, not represented as cross-compiled. | Conditional native release gate | Native runner for each declared OS/architecture plus artifact build provenance; applies only after reactivation. |
| US-13 AC-3 | Standalone release notes identify OS/architectures and include integrity and platform-specific installation guidance. | Conditional documentation/release gate | Per-artifact release manifest/checksum and release notes; applies only after reactivation. |
| US-13 AC-4 | Standalone behavior matches the Python package and does not bundle/replace external device toolchains. | Conditional CLI differential and packaging check | Same contract fixture suite against package and executable, plus artifact-content inspection; applies only after reactivation. |