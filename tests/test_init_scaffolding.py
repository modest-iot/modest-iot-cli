"""Exercise the ``init`` command boundary and safe project-file writer."""

import json
from pathlib import Path

import pytest
from click import unstyle
from typer.testing import CliRunner

from modest_iot_cli import scaffolding
from modest_iot_cli.cli import app
from modest_iot_cli.compatibility import CompatibilityPolicy
from modest_iot_cli.contracts import ExitCode
from modest_iot_cli.scaffolding import (
    ProjectRequest,
    ProjectRequestError,
    initialize_project,
)

runner = CliRunner()


def test_init_rejects_unverified_selection_without_creating_destination(
    tmp_path, monkeypatch
) -> None:
    """Return a typed rejection and leave the requested project absent.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.
    """
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app,
        [
            "init",
            "weather-node",
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.candidate",
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert result.stderr == ""
    assert json.loads(result.stdout)["result"]["kind"] == "compatibility_rejected"
    assert not (tmp_path / "weather-node").exists()


def test_init_help_does_not_require_project_options() -> None:
    """Show operation options without requiring values or dispatching init.

    Returns:
        ``None``.
    """
    result = runner.invoke(app, ["init", "--help"])

    assert result.exit_code == ExitCode.SUCCESS
    help_output = unstyle(result.stdout)
    assert "--edition" in help_output
    assert "--build-integration" in help_output
    assert "--board" in help_output


def test_init_rejects_unsafe_project_name_before_dispatch(
    tmp_path, monkeypatch
) -> None:
    """Reject path traversal as an input error before filesystem changes.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.
    """
    monkeypatch.chdir(tmp_path)
    escape_name = f"../{tmp_path.name}-outside"
    result = runner.invoke(
        app,
        [
            "init",
            escape_name,
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.candidate",
        ],
    )

    assert result.exit_code == ExitCode.INPUT_ERROR
    assert result.stdout == ""
    assert "single path segment" in result.stderr
    assert not (tmp_path.parent / f"{tmp_path.name}-outside").exists()


def test_missing_exact_release_mapping_is_an_input_error() -> None:
    """Report an unmapped edition before compatibility dispatch.

    Returns:
        ``None``.
    """
    result = runner.invoke(
        app,
        [
            "init",
            "idf-node",
            "--edition",
            "esp-idf",
            "--build-integration",
            "esp-idf",
            "--board",
            "board.candidate",
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.INPUT_ERROR
    assert result.stdout == ""
    assert "exact framework release" in result.stderr


def test_file_writer_creates_synthetic_files_with_sorted_paths(tmp_path) -> None:
    """Write synthetic fixture files and return normalized sorted paths.

    Args:
        tmp_path: Isolated parent directory for the fixture project.

    Returns:
        ``None``.

    Side Effects:
        Creates only files under the temporary project destination.
    """
    destination = tmp_path / "project"

    result = scaffolding.write_project_files(
        destination,
        {"src/main.cpp": "int main() {}\n", "README.md": "Fixture only.\n"},
    )

    assert result.exit_code == ExitCode.SUCCESS
    assert result.result == {
        "kind": "generated",
        "written_paths": ["README.md", "src/main.cpp"],
    }
    assert (destination / "README.md").read_text(encoding="utf-8") == "Fixture only.\n"
    assert (destination / "src/main.cpp").read_text(
        encoding="utf-8"
    ) == "int main() {}\n"


def test_file_writer_preserves_an_existing_destination(tmp_path) -> None:
    """Report the pre-existing entry without replacing its bytes.

    Args:
        tmp_path: Isolated parent directory for the fixture project.

    Returns:
        ``None``.

    Side Effects:
        Creates an existing user-owned file in the temporary directory.
    """
    destination = tmp_path / "project"
    destination.mkdir()
    existing_file = destination / "README.md"
    existing_file.write_text("user-owned\n", encoding="utf-8")

    result = scaffolding.write_project_files(destination, {"README.md": "generated\n"})

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert result.result == {
        "kind": "destination_conflict_rejected",
        "destination_conflicts": ["README.md"],
    }
    assert existing_file.read_text(encoding="utf-8") == "user-owned\n"


@pytest.mark.parametrize(
    "relative_path", ["../escape.txt", "/absolute.txt", "src\\main.cpp"]
)
def test_file_writer_rejects_unsafe_template_paths(tmp_path, relative_path) -> None:
    """Reject paths that could escape or ambiguously address the project root.

    Args:
        tmp_path: Isolated parent directory for the fixture project.
        relative_path: Unsafe path variant supplied by the parameterized test.

    Returns:
        ``None``.
    """
    destination = tmp_path / "project"

    result = scaffolding.write_project_files(
        destination, {relative_path: "not written"}
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert result.result["kind"] == "generation_failed"
    assert result.result["diagnostic"]["stage"] == "planning"
    assert not destination.exists()
    assert not (tmp_path / "escape.txt").exists()


def test_file_writer_rolls_back_partial_destination_on_write_failure(
    tmp_path, monkeypatch
) -> None:
    """Remove files already written when a later commit operation fails.

    Args:
        tmp_path: Isolated parent directory for the fixture project.
        monkeypatch: Pytest fixture used to inject a controlled write failure.

    Returns:
        ``None``.
    """
    destination = tmp_path / "project"
    original_copy = scaffolding._copy_staged_file
    copied = 0

    def fail_on_second_file(source, target):
        """Raise on the second staged copy to exercise rollback.

        Args:
            source: Staged source path.
            target: Destination path for the staged source.

        Returns:
            The original copy result for the first file.

        Raises:
            OSError: On the second copy attempt, simulating a write failure.
        """
        nonlocal copied
        copied += 1
        if copied == 2:
            raise OSError("simulated write failure")
        return original_copy(source, target)

    monkeypatch.setattr(scaffolding, "_copy_staged_file", fail_on_second_file)

    result = scaffolding.write_project_files(
        destination,
        {"a.txt": "first", "b.txt": "second"},
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert result.result["kind"] == "generation_failed"
    assert result.result["diagnostic"]["stage"] == "writing"
    assert result.result["diagnostic"]["rollback_completed"] is True
    assert not destination.exists()


def test_project_request_normalizes_cli_ids_and_keeps_roles_distinct() -> None:
    """Map CLI tokens to metadata IDs without merging component roles.

    Returns:
        ``None``.
    """
    request = ProjectRequest.from_cli(
        name="device",
        framework_edition="arduino",
        build_integration="arduino-cli",
        board_id="board.fixture",
        sensor_ids=["sensor.temperature"],
        actuator_ids=["actuator.led"],
        connectivity="none",
    )

    assert request.framework_edition == "arduino"
    assert request.build_integration == "arduino_cli"
    assert request.component_ids == ("sensor.temperature", "actuator.led")
    assert request.manifest("v2.1.0").to_dict() == {
        "schema_version": 1,
        "framework_edition": "arduino",
        "framework_release": "v2.1.0",
        "ecosystem_train": None,
        "build_integration": "arduino_cli",
        "board_id": "board.fixture",
        "simulator": None,
    }


def test_init_generates_reviewed_arduino_cli_status_indicator_project(
    tmp_path, monkeypatch
) -> None:
    """Generate and compare the exact evidence-backed project snapshot.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.

    Side Effects:
        Creates the generated status-indicator project below ``tmp_path``.
    """
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app,
        [
            "init",
            "status-indicator",
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.esp32-devkit-v1",
            "--actuator",
            "actuator.status_indicator_led",
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.SUCCESS
    envelope = json.loads(result.stdout)
    assert envelope["result"]["kind"] == "generated"
    assert envelope["result"]["written_paths"] == [
        "README.md",
        "miot-project.json",
        "status-indicator.ino",
    ]

    actual_project = tmp_path / "status-indicator"
    expected_project = (
        Path(__file__).parent
        / "fixtures"
        / "generated"
        / "arduino_cli_esp32_devkit_v1_status_indicator"
    )
    actual_files = {
        path.relative_to(actual_project).as_posix(): path.read_bytes()
        for path in actual_project.rglob("*")
        if path.is_file()
    }
    expected_files = {
        path.relative_to(expected_project).as_posix(): path.read_bytes() + b"\n"
        for path in expected_project.rglob("*")
        if path.is_file()
    }
    assert actual_files == expected_files
    assert json.loads((actual_project / "miot-project.json").read_text()) == {
        "schema_version": 1,
        "framework_edition": "arduino",
        "framework_release": "v2.1.0",
        "ecosystem_train": None,
        "build_integration": "arduino_cli",
        "board_id": "board.esp32-devkit-v1",
        "simulator": None,
    }


def test_init_rejects_unverified_ide_without_creating_destination(
    tmp_path, monkeypatch
) -> None:
    """Reject an IDE without exact evidence before creating project files.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.
    """
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app,
        [
            "init",
            "status-indicator",
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.esp32-devkit-v1",
            "--actuator",
            "actuator.status_indicator_led",
            "--ide",
            "arduino-ide",
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert json.loads(result.stdout)["result"]["kind"] == "compatibility_rejected"
    assert not (tmp_path / "status-indicator").exists()


def test_init_rejects_unverified_simulator_without_creating_destination(
    tmp_path, monkeypatch
) -> None:
    """Reject a simulator without exact evidence before creating project files.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.
    """
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app,
        [
            "init",
            "status-indicator",
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.esp32-devkit-v1",
            "--actuator",
            "actuator.status_indicator_led",
            "--simulator",
            "wokwi",
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert json.loads(result.stdout)["result"]["kind"] == "compatibility_rejected"
    assert not (tmp_path / "status-indicator").exists()


def test_initialize_project_requires_a_target_renderer_even_after_policy_accepts(
    tmp_path, monkeypatch
) -> None:
    """Keep the project absent when no reviewed target renderer is registered.

    Args:
        tmp_path: Isolated parent directory for the requested project.
        monkeypatch: Pytest fixture used to isolate the policy gate only.

    Returns:
        ``None``.
    """
    request = ProjectRequest.from_cli(
        name="device",
        framework_edition="arduino",
        build_integration="arduino-cli",
        board_id="board.fixture",
    )
    policy = CompatibilityPolicy([], [], [])
    monkeypatch.setattr(policy, "evaluate", lambda selection: ())

    result = initialize_project(request, "v2.1.0", policy, tmp_path)

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert result.result["kind"] == "generation_failed"
    assert result.result["diagnostic"]["stage"] == "rendering"
    assert not (tmp_path / "device").exists()


@pytest.mark.parametrize(
    "configuration_options",
    [
        ["sensor.temperature.period=1", "sensor.temperature.period=2"],
        ["sensor.temperature.period=null"],
        ["sensor.temperature.period=[]"],
        ["sensor.temperature.period=NaN"],
    ],
)
def test_project_request_rejects_duplicate_or_non_scalar_configuration(
    configuration_options,
) -> None:
    """Reject malformed or duplicate config values without exposing values.

    Args:
        configuration_options: Invalid assignments supplied by the test case.

    Returns:
        ``None``.

    Raises:
        ProjectRequestError: If parsing detects the invalid assignments.
    """
    with pytest.raises(ProjectRequestError):
        ProjectRequest.from_cli(
            name="device",
            framework_edition="arduino",
            build_integration="arduino-cli",
            board_id="board.fixture",
            configuration_options=configuration_options,
        )


def test_valid_configuration_values_are_not_echoed_in_rejection_json(
    tmp_path, monkeypatch
) -> None:
    """Keep a syntactically valid secret-like value out of diagnostics.

    Args:
        tmp_path: Isolated command working directory.
        monkeypatch: Pytest fixture used to set that working directory.

    Returns:
        ``None``.
    """
    monkeypatch.chdir(tmp_path)
    secret_value = 'sensor.temperature.api_key="private-sentinel"'

    result = runner.invoke(
        app,
        [
            "init",
            "device",
            "--edition",
            "arduino",
            "--build-integration",
            "arduino-cli",
            "--board",
            "board.candidate",
            "--sensor",
            "sensor.temperature",
            "--config",
            secret_value,
            "--json",
        ],
    )

    assert result.exit_code == ExitCode.OPERATION_FAILED
    assert "private-sentinel" not in result.stdout
    assert "private-sentinel" not in result.stderr
    assert not (tmp_path / "device").exists()
