"""Shared CLI result and project-manifest contracts."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from enum import IntEnum, StrEnum
from pathlib import Path
from typing import Mapping, TextIO, TypeAlias

JsonValue: TypeAlias = (
    None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
)


class CommandName(StrEnum):
    """Names of CLI commands represented by shared request/result contracts."""

    INIT = "init"
    CATALOG = "catalog"
    DOCTOR = "doctor"
    AGENT_SYNC = "agent sync"
    DOCS = "docs"


class ExitCode(IntEnum):
    """Process statuses used by the documented CLI contract."""

    SUCCESS = 0
    OPERATION_FAILED = 1
    INPUT_ERROR = 2


class ContractError(ValueError):
    """Raised when input or output violates a documented schema contract."""


class ProjectManifestError(ContractError):
    """Raised when a project manifest is unreadable or invalid."""


class ResultContractError(ContractError):
    """Raised when a command result cannot be represented by schema version 1."""


@dataclass(frozen=True, slots=True)
class CommandRequest:
    """Command input payload passed from the CLI boundary to command logic.

    Attributes:
        command: A known command name, normalized to ``CommandName``.
        inputs: Command arguments keyed by string names.
    """

    command: CommandName | str
    inputs: Mapping[str, JsonValue]

    def __post_init__(self) -> None:
        """Normalize the command name and reject malformed input mappings."""
        try:
            command = CommandName(self.command)
        except (TypeError, ValueError) as error:
            raise ContractError("Unknown command in request.") from error
        object.__setattr__(self, "command", command)
        if not isinstance(self.inputs, Mapping) or any(
            not isinstance(key, str) for key in self.inputs
        ):
            raise ContractError(
                "Command request inputs must be an object with string keys."
            )


_RESULT_KINDS = {
    CommandName.INIT: frozenset(
        {
            "generated",
            "compatibility_rejected",
            "destination_conflict_rejected",
            "generation_failed",
        }
    ),
    CommandName.CATALOG: frozenset({"catalog"}),
    CommandName.DOCTOR: frozenset({"doctor"}),
    CommandName.AGENT_SYNC: frozenset(
        {"applied", "no_changes", "unavailable", "conflicted", "failed"}
    ),
    CommandName.DOCS: frozenset({"documentation"}),
}


@dataclass(frozen=True, slots=True)
class CommandResult:
    """Validated outcome for a dispatched command.

    Attributes:
        command: The command that produced this result.
        result: Command-specific JSON data containing a recognized ``kind``.
        exit_code: The process status associated with the outcome.
    """

    command: CommandName | str
    result: Mapping[str, JsonValue]
    exit_code: ExitCode = ExitCode.SUCCESS

    def __post_init__(self) -> None:
        """Normalize and validate the command, result kind, and exit status."""
        try:
            command = CommandName(self.command)
        except (TypeError, ValueError) as error:
            raise ResultContractError("Unknown command in result envelope.") from error
        object.__setattr__(self, "command", command)

        if not isinstance(self.result, Mapping):
            raise ResultContractError("Command result must be an object.")
        if any(not isinstance(key, str) for key in self.result):
            raise ResultContractError("Command result object keys must be strings.")
        kind = self.result.get("kind")
        if not isinstance(kind, str) or kind not in _RESULT_KINDS[command]:
            raise ResultContractError("Unknown result kind for command.")

        if isinstance(self.exit_code, bool) or not isinstance(self.exit_code, int):
            raise ResultContractError("Process exit code must be an integer.")
        try:
            exit_code = ExitCode(self.exit_code)
        except (TypeError, ValueError) as error:
            raise ResultContractError("Unknown process exit code.") from error
        object.__setattr__(self, "exit_code", exit_code)

    def envelope(self) -> dict[str, JsonValue]:
        """Return the schema-v1 JSON object for this command result."""
        return {
            "schema_version": 1,
            "command": self.command.value,
            "result": dict(self.result),
        }


def serialize_result(result: CommandResult) -> str:
    """Serialize a schema-v1 result envelope as compact JSON plus a newline.

    Raises:
        ResultContractError: If the result contains values unsupported by JSON.
    """
    try:
        encoded = json.dumps(
            result.envelope(),
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
    except (TypeError, ValueError) as error:
        raise ResultContractError(
            "Command result contains a non-JSON value."
        ) from error
    return f"{encoded}\n"


def write_result(
    result: CommandResult,
    *,
    json_output: bool,
    human_output: str | None = None,
    stdout: TextIO | None = None,
) -> ExitCode:
    """Write a dispatched result to stdout and return its process status.

    JSON mode emits the schema-v1 envelope; human mode requires ``human_output``.
    This function never writes diagnostics to stderr.
    """
    stream = stdout if stdout is not None else sys.stdout
    if json_output:
        stream.write(serialize_result(result))
    else:
        if human_output is None:
            raise ValueError("Human-readable output is required when JSON is disabled.")
        stream.write(f"{human_output.rstrip()}\n")
    return result.exit_code


def write_input_error(message: str, *, stderr: TextIO | None = None) -> ExitCode:
    """Write a pre-dispatch diagnostic to stderr and return the input-error status."""
    stream = stderr if stderr is not None else sys.stderr
    stream.write(f"{message.rstrip()}\n")
    return ExitCode.INPUT_ERROR


@dataclass(frozen=True, slots=True)
class ProjectManifest:
    """Schema-v1 project metadata consumed by generation and diagnostic commands.

    Optional values remain ``None`` when the corresponding project selection is
    absent. The manifest records target metadata without asserting hardware support.
    """

    schema_version: int
    framework_edition: str | None
    framework_release: str | None
    ecosystem_train: str | None
    build_integration: str | None
    board_id: str | None
    simulator: str | None

    def __post_init__(self) -> None:
        """Require schema version 1 and valid optional identifiers."""
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ProjectManifestError("Unsupported project manifest schema version.")
        _validate_optional_identifier(
            "framework_edition", self.framework_edition, {"arduino", "esp_idf"}
        )
        _validate_optional_identifier(
            "build_integration",
            self.build_integration,
            {"arduino_cli", "platformio", "esp_idf", "cmake"},
        )
        _validate_optional_identifier("simulator", self.simulator, {"wokwi"})
        for name in ("framework_release", "ecosystem_train", "board_id"):
            _validate_optional_identifier(name, getattr(self, name))

    @classmethod
    def from_mapping(cls, value: Mapping[str, object]) -> ProjectManifest:
        """Build a manifest from a mapping containing all schema-v1 fields.

        Unknown properties are ignored to allow forward-compatible readers.
        """
        if not isinstance(value, Mapping):
            raise ProjectManifestError("Project manifest must be a JSON object.")
        fields = (
            "schema_version",
            "framework_edition",
            "framework_release",
            "ecosystem_train",
            "build_integration",
            "board_id",
            "simulator",
        )
        missing = [field for field in fields if field not in value]
        if missing:
            raise ProjectManifestError(
                "Project manifest is missing required properties."
            )
        return cls(**{field: value[field] for field in fields})  # type: ignore[arg-type]

    @classmethod
    def from_json(cls, source: str | bytes) -> ProjectManifest:
        """Parse and validate a JSON-encoded project manifest."""
        try:
            value = json.loads(source)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as error:
            raise ProjectManifestError("Project manifest is not valid JSON.") from error
        if not isinstance(value, Mapping):
            raise ProjectManifestError("Project manifest must be a JSON object.")
        return cls.from_mapping(value)

    @classmethod
    def read(cls, path: str | Path) -> ProjectManifest:
        """Read and validate a manifest file from ``path``."""
        try:
            source = Path(path).read_bytes()
        except OSError as error:
            raise ProjectManifestError("Project manifest could not be read.") from error
        return cls.from_json(source)

    def to_dict(self) -> dict[str, JsonValue]:
        """Return the manifest fields as a JSON-compatible dictionary."""
        return {
            "schema_version": self.schema_version,
            "framework_edition": self.framework_edition,
            "framework_release": self.framework_release,
            "ecosystem_train": self.ecosystem_train,
            "build_integration": self.build_integration,
            "board_id": self.board_id,
            "simulator": self.simulator,
        }

    def to_json(self) -> str:
        """Serialize the manifest as indented JSON with a trailing newline."""
        return f"{json.dumps(self.to_dict(), ensure_ascii=False, indent=2)}\n"

    def write(self, path: str | Path) -> None:
        """Write the manifest to ``path`` as UTF-8 JSON."""
        Path(path).write_text(self.to_json(), encoding="utf-8")


def _validate_optional_identifier(
    name: str, value: object, allowed: set[str] | None = None
) -> None:
    """Validate a nullable string field and, when provided, its allowed values."""
    if value is None:
        return
    if not isinstance(value, str) or not value:
        raise ProjectManifestError(
            f"Project manifest property {name} must be a non-empty string or null."
        )
    if allowed is not None and value not in allowed:
        raise ProjectManifestError(
            f"Project manifest property {name} has an invalid value."
        )
