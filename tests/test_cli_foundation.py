import json
import tomllib
from io import StringIO
from pathlib import Path

import pytest
from typer.testing import CliRunner

from modest_iot_cli.cli import app
from modest_iot_cli.contracts import (
    CommandName,
    CommandRequest,
    CommandResult,
    ContractError,
    ExitCode,
    ProjectManifest,
    ProjectManifestError,
    ResultContractError,
    serialize_result,
    write_input_error,
    write_result,
)

runner = CliRunner()


def test_root_help_exits_successfully_without_dispatching() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == ExitCode.SUCCESS
    assert "Usage:" in result.output
    assert '"schema_version"' not in result.output


def test_invocation_without_command_displays_help_without_dispatching() -> None:
    result = runner.invoke(app)

    assert result.exit_code == ExitCode.SUCCESS
    assert "Usage:" in result.output
    assert '"schema_version"' not in result.output


def test_root_version_matches_project_metadata_without_dispatching() -> None:
    project = tomllib.loads(
        (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    )

    result = runner.invoke(app, ["--version"])

    assert result.exit_code == ExitCode.SUCCESS
    assert result.output.strip() == f"miot {project['project']['version']}"


def test_root_version_short_option_is_supported() -> None:
    project = tomllib.loads(
        (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    )

    result = runner.invoke(app, ["-V"])

    assert result.exit_code == ExitCode.SUCCESS
    assert result.output.strip() == f"miot {project['project']['version']}"


def test_unknown_option_is_a_pre_dispatch_input_error() -> None:
    result = runner.invoke(app, ["--unknown-option"])

    assert result.exit_code == ExitCode.INPUT_ERROR
    assert "Error" in result.stderr
    assert result.stdout == ""


def test_json_result_uses_one_stdout_envelope_and_preserves_exit_code() -> None:
    stdout = StringIO()
    command_result = CommandResult(
        "catalog", {"kind": "catalog", "components": []}, ExitCode.SUCCESS
    )

    exit_code = write_result(command_result, json_output=True, stdout=stdout)

    assert exit_code == ExitCode.SUCCESS
    assert stdout.getvalue() == (
        '{"schema_version":1,"command":"catalog",'
        '"result":{"kind":"catalog","components":[]}}\n'
    )
    assert json.loads(stdout.getvalue()) == command_result.envelope()


def test_dispatched_failure_is_written_only_to_stdout(capsys) -> None:
    command_result = CommandResult(
        "agent sync",
        {"kind": "unavailable", "reason": "no_compatible_pack"},
        ExitCode.OPERATION_FAILED,
    )

    exit_code = write_result(command_result, json_output=True)
    captured = capsys.readouterr()

    assert exit_code == ExitCode.OPERATION_FAILED
    assert json.loads(captured.out)["result"]["kind"] == "unavailable"
    assert captured.err == ""


def test_pre_dispatch_error_is_written_only_to_stderr(capsys) -> None:
    exit_code = write_input_error("Invalid option.")
    captured = capsys.readouterr()

    assert exit_code == ExitCode.INPUT_ERROR
    assert captured.out == ""
    assert captured.err == "Invalid option.\n"


def test_command_request_normalizes_command_and_rejects_unknown_commands() -> None:
    request = CommandRequest("agent sync", {"scope": "junie"})

    assert request.command is CommandName.AGENT_SYNC
    with pytest.raises(ContractError, match="Unknown command"):
        CommandRequest("not-a-command", {})


def test_result_serialization_rejects_unknown_kind_and_non_finite_numbers() -> None:
    with pytest.raises(ResultContractError, match="Unknown result kind"):
        CommandResult("catalog", {"kind": "not_catalog"})

    result = CommandResult("docs", {"kind": "documentation", "url": float("nan")})
    with pytest.raises(ResultContractError, match="non-JSON value"):
        serialize_result(result)


def test_manifest_round_trips_and_ignores_unknown_properties(tmp_path) -> None:
    manifest = ProjectManifest.from_json(
        '{"schema_version":1,"framework_edition":"arduino",'
        '"framework_release":"v2.1.0","ecosystem_train":null,'
        '"build_integration":"arduino_cli","board_id":"board-id",'
        '"simulator":null,"future_property":"ignored"}'
    )
    path = tmp_path / "miot-project.json"

    manifest.write(path)
    restored = ProjectManifest.read(path)

    assert restored == manifest
    assert json.loads(path.read_text(encoding="utf-8")) == manifest.to_dict()


@pytest.mark.parametrize(
    "source",
    [
        '{"schema_version":true,"framework_edition":null,"framework_release":null,'
        '"ecosystem_train":null,"build_integration":null,"board_id":null,"simulator":null}',
        '{"schema_version":1,"framework_edition":"unknown","framework_release":null,'
        '"ecosystem_train":null,"build_integration":null,"board_id":null,"simulator":null}',
        '{"schema_version":1,"framework_edition":null,"framework_release":null,'
        '"ecosystem_train":null,"build_integration":null,"board_id":null}',
        "not-json",
    ],
)
def test_manifest_rejects_invalid_or_incomplete_documents(source: str) -> None:
    with pytest.raises(ProjectManifestError):
        ProjectManifest.from_json(source)
