"""Validate project requests and write generated files without overwriting users.

This module provides the typed ``init`` request boundary and transactional file
writer. It deliberately contains no framework templates: a target must have
reviewed generated-output evidence and matching templates before generation is
enabled.
"""

from __future__ import annotations

import json
import math
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable, Mapping, TypeAlias

from .compatibility import CompatibilityPolicy, CompatibilityViolation, ProjectSelection
from .contracts import CommandResult, ExitCode, ProjectManifest

JsonScalar: TypeAlias = str | int | float | bool
ProjectFileRenderer: TypeAlias = Callable[["ProjectRequest", str], Mapping[str, str]]

_EDITION_TOKENS = {"arduino": "arduino", "esp-idf": "esp_idf"}
_INTEGRATION_TOKENS = {
    "arduino-cli": "arduino_cli",
    "platformio": "platformio",
    "esp-idf": "esp_idf",
    "cmake": "cmake",
}
_IDE_TOKENS = {"arduino-ide", "clion"}
_SIMULATOR_TOKENS = {"wokwi"}


class ProjectRequestError(ValueError):
    """Raised when CLI values do not form a well-shaped project request."""


@dataclass(frozen=True, slots=True)
class ComponentConfiguration:
    """One scalar configuration value supplied for a selected component.

    Attributes:
        component_id: Catalog identifier to which the value applies.
        key: Component configuration key.
        value: JSON string, number, or boolean supplied by the user.
    """

    component_id: str
    key: str
    value: JsonScalar


@dataclass(frozen=True, slots=True)
class ProjectRequest:
    """Typed project selection after CLI tokens are normalized.

    Attributes:
        name: Single path-segment project name.
        framework_edition: Metadata edition identifier.
        build_integration: Metadata build-integration identifier.
        board_id: Canonical board catalog identifier.
        sensor_ids: Selected sensor identifiers in user-supplied order.
        actuator_ids: Selected actuator identifiers in user-supplied order.
        connectivity_id: Selected connectivity identifier, or ``None``.
        ide: Optional IDE token, independent from build integration.
        simulator: Optional simulator token.
        configurations: Parsed component scalar values in user-supplied order.
    """

    name: str
    framework_edition: str
    build_integration: str
    board_id: str
    sensor_ids: tuple[str, ...]
    actuator_ids: tuple[str, ...]
    connectivity_id: str | None
    ide: str | None
    simulator: str | None
    configurations: tuple[ComponentConfiguration, ...]

    @classmethod
    def from_cli(
        cls,
        *,
        name: str,
        framework_edition: str,
        build_integration: str,
        board_id: str,
        sensor_ids: Iterable[str] | None = None,
        actuator_ids: Iterable[str] | None = None,
        connectivity: str | None = None,
        ide: str | None = None,
        simulator: str | None = None,
        configuration_options: Iterable[str] | None = None,
    ) -> ProjectRequest:
        """Validate CLI fields and normalize them into a project request.

        Args:
            name: Requested project directory name.
            framework_edition: Public CLI edition token.
            build_integration: Public CLI build-integration token.
            board_id: Canonical board identifier.
            sensor_ids: Repeatable sensor IDs, if supplied.
            actuator_ids: Repeatable actuator IDs, if supplied.
            connectivity: Connectivity ID or the literal ``none``.
            ide: Optional documented IDE token.
            simulator: Optional documented simulator token.
            configuration_options: Repeatable ``COMPONENT.KEY=JSON_SCALAR`` values.

        Returns:
            A validated request with metadata identifiers normalized.

        Raises:
            ProjectRequestError: If a name, selection token, identifier,
                duplicate, or configuration value violates the CLI contract.
        """
        validate_project_name(name)
        try:
            edition = _EDITION_TOKENS[framework_edition]
        except (KeyError, TypeError) as error:
            raise ProjectRequestError(
                "--edition must be arduino or esp-idf."
            ) from error
        try:
            integration = _INTEGRATION_TOKENS[build_integration]
        except (KeyError, TypeError) as error:
            raise ProjectRequestError(
                "--build-integration must be arduino-cli, platformio, esp-idf, or cmake."
            ) from error

        board = _required_identifier(board_id, "--board")
        sensors = tuple(
            _component_identifier(item, "--sensor") for item in sensor_ids or ()
        )
        actuators = tuple(
            _component_identifier(item, "--actuator") for item in actuator_ids or ()
        )
        if connectivity is None or connectivity == "none":
            connectivity_id = None
        else:
            connectivity_id = _component_identifier(connectivity, "--connectivity")

        selected_ids = (
            *sensors,
            *actuators,
            *((connectivity_id,) if connectivity_id else ()),
        )
        if len(selected_ids) != len(set(selected_ids)):
            raise ProjectRequestError("Selected component IDs must be unique.")

        if ide is not None and ide not in _IDE_TOKENS:
            raise ProjectRequestError("--ide must be arduino-ide or clion.")
        if simulator is not None and simulator not in _SIMULATOR_TOKENS:
            raise ProjectRequestError("--simulator must be wokwi.")

        return cls(
            name=name,
            framework_edition=edition,
            build_integration=integration,
            board_id=board,
            sensor_ids=sensors,
            actuator_ids=actuators,
            connectivity_id=connectivity_id,
            ide=ide,
            simulator=simulator,
            configurations=parse_configuration_options(configuration_options or ()),
        )

    @property
    def component_ids(self) -> tuple[str, ...]:
        """Return selected component IDs grouped in request order by role."""
        return (
            *self.sensor_ids,
            *self.actuator_ids,
            *((self.connectivity_id,) if self.connectivity_id else ()),
        )

    def selection(self, framework_release: str) -> ProjectSelection:
        """Create the exact compatibility selection for this request.

        Args:
            framework_release: Resolved exact release for the selected edition.

        Returns:
            A policy selection preserving the request's component order.
        """
        return ProjectSelection(
            self.framework_edition,
            framework_release,
            self.build_integration,
            self.board_id,
            self.component_ids,
        )

    def manifest(self, framework_release: str) -> ProjectManifest:
        """Build the schema-v1 manifest corresponding to this request.

        Args:
            framework_release: Resolved exact release for the selected edition.

        Returns:
            Manifest values matching the normalized target selection; no build
            or hardware qualification is implied.
        """
        return ProjectManifest(
            schema_version=1,
            framework_edition=self.framework_edition,
            framework_release=framework_release,
            ecosystem_train=None,
            build_integration=self.build_integration,
            board_id=self.board_id,
            simulator=self.simulator,
        )


def validate_project_name(name: str) -> None:
    """Require a project name that cannot escape its destination parent.

    Args:
        name: User-supplied project directory name.

    Raises:
        ProjectRequestError: If the value is empty, a path, or a dot segment.
    """
    if (
        not isinstance(name, str)
        or not name.strip()
        or name in {".", ".."}
        or "/" in name
        or "\\" in name
        or "\0" in name
    ):
        raise ProjectRequestError("NAME must be a non-empty single path segment.")


def parse_configuration_options(
    options: Iterable[str],
) -> tuple[ComponentConfiguration, ...]:
    """Parse unique component configuration assignments without exposing values.

    Args:
        options: Strings in the form ``COMPONENT_ID.KEY=JSON_SCALAR``.

    Returns:
        Parsed configurations in their original order.

    Raises:
        ProjectRequestError: If an assignment is malformed, duplicated, or
            contains a non-scalar/non-finite JSON value.
    """
    parsed: list[ComponentConfiguration] = []
    seen: set[tuple[str, str]] = set()
    for option in options:
        if not isinstance(option, str) or "=" not in option:
            raise ProjectRequestError("--config must use COMPONENT_ID.KEY=JSON_SCALAR.")
        target, raw_value = option.split("=", 1)
        component_id, separator, key = target.rpartition(".")
        if not separator or not component_id or not key or "=" in component_id:
            raise ProjectRequestError("--config must use COMPONENT_ID.KEY=JSON_SCALAR.")
        _component_identifier(component_id, "--config component ID")
        if not key.strip():
            raise ProjectRequestError("--config key must not be empty.")
        identity = (component_id, key)
        if identity in seen:
            raise ProjectRequestError(
                "Configuration keys must be unique per component."
            )
        seen.add(identity)
        try:
            value = json.loads(raw_value)
        except (json.JSONDecodeError, TypeError) as error:
            raise ProjectRequestError(
                "--config value must be a JSON scalar."
            ) from error
        if not isinstance(value, (str, int, float, bool)) or (
            isinstance(value, float) and not math.isfinite(value)
        ):
            raise ProjectRequestError("--config value must be a finite JSON scalar.")
        parsed.append(ComponentConfiguration(component_id, key, value))
    return tuple(parsed)


def initialize_project(
    request: ProjectRequest,
    framework_release: str,
    compatibility_policy: CompatibilityPolicy,
    destination_parent: str | Path,
    *,
    renderer: ProjectFileRenderer | None = None,
) -> CommandResult:
    """Validate a complete selection before any project rendering or writes.

    Args:
        request: Typed request produced by :meth:`ProjectRequest.from_cli`.
        framework_release: Resolved exact release identifier.
        compatibility_policy: Validated metadata/evidence policy.
        destination_parent: Directory beneath which the named project belongs.
        renderer: Optional target-specific renderer. The CLI currently supplies
            none because no exact target has both reviewed evidence and templates.

    Returns:
        A typed compatibility rejection, generation failure, or file-writer result.

    Side Effects:
        Calls ``renderer`` only after compatibility checks pass; a renderer may
        produce file contents, which are then committed by the safe writer.
        Without a renderer this function never mutates the filesystem.
    """
    violations = _request_violations(request, framework_release, compatibility_policy)
    if violations:
        return CommandResult(
            "init",
            {
                "kind": "compatibility_rejected",
                "violations": [violation.to_dict() for violation in violations],
            },
            ExitCode.OPERATION_FAILED,
        )

    if renderer is None:
        return _generation_failure(
            "rendering",
            "No reviewed generated-project template is available for this exact selection.",
            (),
            None,
        )
    try:
        files = renderer(request, framework_release)
    except (OSError, ValueError):
        return _generation_failure(
            "rendering", "Project templates could not be rendered.", (), None
        )
    destination = Path(destination_parent) / request.name
    return write_project_files(destination, files)


def _request_violations(
    request: ProjectRequest,
    framework_release: str,
    policy: CompatibilityPolicy,
) -> tuple[CompatibilityViolation, ...]:
    """Combine exact-target policy results with Phase 1 request constraints.

    Args:
        request: Typed and normalized project request.
        framework_release: Exact resolved framework release.
        policy: Compatibility metadata and reviewed evidence policy.

    Returns:
        Deduplicated violations sorted by code and selection paths.
    """
    violations = list(policy.evaluate(request.selection(framework_release)))
    if request.build_integration == "cmake":
        violations.append(
            CompatibilityViolation(
                "unsupported_selection",
                "Generic native CMake is outside the Phase 1 support baseline.",
                ("build_integration",),
            )
        )

    for component_id, expected_kind in (
        *((component_id, "sensor") for component_id in request.sensor_ids),
        *((component_id, "actuator") for component_id in request.actuator_ids),
        *(
            (request.connectivity_id, "connectivity")
            for _ in (0,)
            if request.connectivity_id
        ),
    ):
        actual_kind = policy.component_kind(component_id, framework_release)
        if actual_kind is not None and actual_kind != expected_kind:
            violations.append(
                CompatibilityViolation(
                    "unsupported_selection",
                    f"Component {component_id} is not declared as a {expected_kind}.",
                    (f"components.{component_id}", expected_kind),
                )
            )

    if request.ide == "arduino-ide" and request.build_integration != "arduino_cli":
        violations.append(
            CompatibilityViolation(
                "unsupported_selection",
                "The Arduino IDE selection requires the arduino-cli build integration.",
                ("ide", "build_integration"),
            )
        )
    if request.ide == "clion" and request.build_integration != "platformio":
        violations.append(
            CompatibilityViolation(
                "unsupported_selection",
                "The CLion selection is modeled for the PlatformIO integration only.",
                ("ide", "build_integration"),
            )
        )
    if request.configurations:
        violations.append(
            CompatibilityViolation(
                "invalid_component_configuration",
                "Typed component configuration validation is not available in this release.",
                tuple(
                    sorted(
                        {
                            f"components.{item.component_id}.configuration.{item.key}"
                            for item in request.configurations
                        }
                    )
                ),
            )
        )
    if request.simulator is not None:
        violations.append(
            CompatibilityViolation(
                "unverified_simulation_scenario",
                "No reviewed simulator scenario exists for the exact project selection.",
                ("simulator", "board", "components"),
            )
        )

    unique = {
        (violation.code, violation.message, violation.selection_paths): violation
        for violation in violations
    }
    return tuple(
        sorted(unique.values(), key=lambda item: (item.code, item.selection_paths))
    )


def write_project_files(
    destination: str | Path,
    files: Mapping[str, str],
) -> CommandResult:
    """Stage and transactionally write new files without replacing user data.

    Args:
        destination: New project root directory; an existing path is a conflict.
        files: Relative POSIX paths and UTF-8 text contents produced by a renderer.

    Returns:
        A schema-v1 ``init`` result with sorted written paths, conflicts, or a
        failure diagnostic. Existing files are never overwritten.

    Side Effects:
        Creates the project root and its files only after all rendered contents
        have been staged successfully. A failed commit attempts to remove only
        paths created by this invocation.
    """
    project_root = Path(destination)
    try:
        normalized_files = _validate_rendered_files(files)
    except (TypeError, ValueError) as error:
        return _generation_failure("planning", str(error), (), None)
    if not normalized_files:
        return _generation_failure(
            "planning", "No project files were rendered.", (), None
        )

    if project_root.exists() or project_root.is_symlink():
        return CommandResult(
            "init",
            {
                "kind": "destination_conflict_rejected",
                "destination_conflicts": list(_existing_conflicts(project_root)),
            },
            ExitCode.OPERATION_FAILED,
        )

    stage_root: Path | None = None
    try:
        project_root.parent.mkdir(parents=True, exist_ok=True)
        stage_root = Path(
            tempfile.mkdtemp(
                prefix=f".{project_root.name}.miot-stage-", dir=project_root.parent
            )
        )
        staged_files: dict[PurePosixPath, Path] = {}
        for relative_path, content in normalized_files.items():
            staged = stage_root.joinpath(*relative_path.parts)
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(content.encode("utf-8"))
            staged_files[relative_path] = staged
    except OSError:
        if stage_root is not None:
            shutil.rmtree(stage_root, ignore_errors=True)
        return _generation_failure(
            "writing", "Project files could not be staged.", (), None
        )

    created_directories: list[Path] = []
    created_files: list[PurePosixPath] = []
    try:
        try:
            project_root.mkdir()
        except FileExistsError:
            return CommandResult(
                "init",
                {
                    "kind": "destination_conflict_rejected",
                    "destination_conflicts": list(_existing_conflicts(project_root)),
                },
                ExitCode.OPERATION_FAILED,
            )
        created_directories.append(project_root)
        for relative_path, staged_path in staged_files.items():
            target = project_root.joinpath(*relative_path.parts)
            _ensure_directory(target.parent, project_root, created_directories)
            _copy_staged_file(staged_path, target)
            created_files.append(relative_path)
    except OSError:
        rollback_completed = _rollback_project(
            project_root, created_files, created_directories
        )
        stage = "writing" if rollback_completed else "rollback"
        affected = tuple(
            sorted(
                path.as_posix()
                for path in created_files
                if (project_root.joinpath(*path.parts)).exists()
            )
        )
        return _generation_failure(
            stage,
            "Project files could not be committed; no user-owned files were replaced.",
            affected,
            rollback_completed,
        )
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    return CommandResult(
        "init",
        {
            "kind": "generated",
            "written_paths": sorted(path.as_posix() for path in staged_files),
        },
        ExitCode.SUCCESS,
    )


def _validate_rendered_files(files: Mapping[str, str]) -> dict[PurePosixPath, str]:
    """Validate rendered path/content pairs and return normalized relative paths.

    Args:
        files: Renderer output mapping relative names to text contents.

    Returns:
        A mapping sorted by normalized POSIX path.

    Raises:
        TypeError: If the renderer result is not a mapping of strings.
        ValueError: If a path is absolute, traverses the root, or is duplicated.
    """
    if not isinstance(files, Mapping):
        raise TypeError("Rendered project files must be a mapping.")
    normalized: dict[PurePosixPath, str] = {}
    for raw_path, content in files.items():
        if not isinstance(raw_path, str) or not isinstance(content, str):
            raise TypeError("Rendered project paths and contents must be strings.")
        if not raw_path or "\\" in raw_path or "\0" in raw_path:
            raise ValueError(
                "Rendered project paths must be safe relative POSIX paths."
            )
        path = PurePosixPath(raw_path)
        if (
            path.is_absolute()
            or any(part in {"", ".", ".."} for part in raw_path.split("/"))
            or (path.parts and path.parts[0].endswith(":"))
        ):
            raise ValueError(
                "Rendered project paths must not be absolute or traverse the root."
            )
        if path in normalized:
            raise ValueError(
                "Rendered project paths must be unique after normalization."
            )
        normalized[path] = content
    return dict(sorted(normalized.items(), key=lambda item: item[0].as_posix()))


def _existing_conflicts(project_root: Path) -> tuple[str, ...]:
    """List existing destination entries relative to the project root.

    Args:
        project_root: Existing file, directory, or symbolic link.

    Returns:
        Sorted relative paths, or ``('.',)`` when the root exists but is empty.
    """
    if project_root.is_symlink() or not project_root.is_dir():
        return (".",)
    entries = tuple(
        sorted(
            path.relative_to(project_root).as_posix()
            for path in project_root.rglob("*")
        )
    )
    return entries or (".",)


def _ensure_directory(directory: Path, project_root: Path, created: list[Path]) -> None:
    """Create missing output directories while recording rollback ownership.

    Args:
        directory: Parent directory required by a staged file.
        project_root: The new root created by this writer.
        created: Mutable list of directories created by this invocation.

    Raises:
        OSError: If a path is a non-directory, symlink, or cannot be created.
    """
    relative = directory.relative_to(project_root)
    current = project_root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise OSError("Generated project path resolves through a symbolic link.")
        try:
            current.mkdir()
        except FileExistsError:
            if not current.is_dir():
                raise OSError("Generated project parent is not a directory.")
        else:
            created.append(current)


def _copy_staged_file(source: Path, destination: Path) -> None:
    """Copy a staged file to a new path using exclusive creation.

    Args:
        source: Fully staged UTF-8 file.
        destination: New project path that must not already exist.

    Raises:
        OSError: If exclusive creation or copying fails; a partial new file is
            removed before the error is propagated.
    """
    created = False
    try:
        with (
            source.open("rb") as source_stream,
            destination.open("xb") as target_stream,
        ):
            created = True
            shutil.copyfileobj(source_stream, target_stream)
    except OSError:
        if created:
            destination.unlink(missing_ok=True)
        raise


def _rollback_project(
    project_root: Path,
    created_files: list[PurePosixPath],
    created_directories: list[Path],
) -> bool:
    """Remove only paths created by this operation after a commit failure.

    Args:
        project_root: New destination root created by this writer.
        created_files: Relative files successfully copied by this writer.
        created_directories: Directories created by this writer, root first.

    Returns:
        ``True`` if every owned file and directory was removed successfully.
    """
    rollback_completed = True
    for relative_path in reversed(created_files):
        try:
            project_root.joinpath(*relative_path.parts).unlink(missing_ok=True)
        except OSError:
            rollback_completed = False
    for directory in reversed(created_directories):
        try:
            directory.rmdir()
        except OSError:
            rollback_completed = False
    return rollback_completed


def _generation_failure(
    stage: str,
    message: str,
    affected_paths: Iterable[str],
    rollback_completed: bool | None,
) -> CommandResult:
    """Build the documented schema-v1 generation failure result.

    Args:
        stage: Failure stage from the CLI contract.
        message: Safe diagnostic that excludes user configuration values.
        affected_paths: Paths relative to the project root still affected.
        rollback_completed: Rollback outcome, or ``None`` before mutation.

    Returns:
        An operation-failed ``init`` result with normalized affected paths.
    """
    return CommandResult(
        "init",
        {
            "kind": "generation_failed",
            "diagnostic": {
                "stage": stage,
                "message": message,
                "affected_paths": sorted(affected_paths),
                "rollback_completed": rollback_completed,
            },
        },
        ExitCode.OPERATION_FAILED,
    )


def _required_identifier(value: str, option_name: str) -> str:
    """Require a non-empty identifier for a required project option.

    Args:
        value: Candidate option value.
        option_name: Option label used in the diagnostic.

    Returns:
        The original identifier string.

    Raises:
        ProjectRequestError: If the value is not a non-empty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise ProjectRequestError(f"{option_name} must be a non-empty identifier.")
    return value


def _component_identifier(value: str, option_name: str) -> str:
    """Validate a component identifier and reserve ``=`` for configuration syntax.

    Args:
        value: Candidate component identifier.
        option_name: Option label used in the diagnostic.

    Returns:
        The original component identifier.

    Raises:
        ProjectRequestError: If the identifier is empty or contains ``=``.
    """
    result = _required_identifier(value, option_name)
    if "=" in result:
        raise ProjectRequestError(f"{option_name} component IDs must not contain '='.")
    return result
