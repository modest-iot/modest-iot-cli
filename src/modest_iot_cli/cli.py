"""Define the Typer boundary for the ``miot`` command-line application.

Command handlers translate CLI options into application operations and use the
shared result contracts to keep output channels and process statuses
consistent. This module does not claim support for targets lacking reviewed
generated-output evidence.
"""

from importlib.metadata import version as package_version
from pathlib import Path

import typer

from .catalog import CatalogError
from .compatibility import load_default_compatibility_policy
from .contracts import (
    CommandName,
    CommandResult,
    ExitCode,
    write_input_error,
    write_result,
)
from .releases import ReleaseResolutionError, load_default_release_map
from .scaffolding import ProjectRequest, ProjectRequestError, initialize_project
from .templates import render_project_files

app = typer.Typer(
    name="miot",
    add_completion=False,
    no_args_is_help=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    help="Project scaffolding and verification tools for the Modest IoT ecosystem.",
)


@app.callback(invoke_without_command=True)
def root(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", "-V", is_eager=True),
) -> None:
    """Display root help or the installed package version.

    Args:
        ctx: Typer's invocation context, used to determine whether a command
            was dispatched and to render the root help text.
        version: When true, print the installed distribution version and exit.

    Returns:
        ``None``. The version or root help is written to standard output when
        requested; otherwise command dispatch proceeds normally.

    Raises:
        typer.Exit: With success status after displaying the version or root
            help.

    Side Effects:
        Reads the installed ``modest-iot-cli`` distribution metadata and writes
        requested version or help text to standard output.
    """
    if version:
        typer.echo(f"miot {package_version('modest-iot-cli')}")
        raise typer.Exit()

    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@app.command("init")
def init_command(
    name: str,
    edition: str = typer.Option(..., "--edition"),
    build_integration: str = typer.Option(..., "--build-integration"),
    board: str = typer.Option(..., "--board"),
    sensor: list[str] | None = typer.Option(None, "--sensor"),
    actuator: list[str] | None = typer.Option(None, "--actuator"),
    connectivity: str | None = typer.Option(None, "--connectivity"),
    ide: str | None = typer.Option(None, "--ide"),
    simulator: str | None = typer.Option(None, "--simulator"),
    config: list[str] | None = typer.Option(None, "--config"),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    """Validate and, when reviewed templates exist, initialize a project.

    Args:
        name: Single path-segment project name.
        edition: Public framework edition token.
        build_integration: Public build-integration token.
        board: Canonical board identifier.
        sensor: Repeatable sensor component identifiers.
        actuator: Repeatable actuator component identifiers.
        connectivity: Connectivity identifier or the literal ``none``.
        ide: Optional IDE preference; it does not change the build integration.
        simulator: Optional simulator selection, accepted only with exact evidence.
        config: Repeatable component configuration assignments.
        json_output: Emit the schema-v1 result envelope when true.

    Raises:
        typer.Exit: With the documented input, operation, or success status.

    Side Effects:
        Generates the reviewed Arduino CLI status-indicator target when its
        exact compatibility evidence matches; all other selections are rejected
        before the filesystem writer is reached.
    """
    try:
        request = ProjectRequest.from_cli(
            name=name,
            framework_edition=edition,
            build_integration=build_integration,
            board_id=board,
            sensor_ids=sensor,
            actuator_ids=actuator,
            connectivity=connectivity,
            ide=ide,
            simulator=simulator,
            configuration_options=config,
        )
    except ProjectRequestError as error:
        exit_code = write_input_error(str(error))
        raise typer.Exit(code=int(exit_code))

    try:
        framework_release = load_default_release_map().resolve(
            request.framework_edition
        )
        policy = load_default_compatibility_policy()
    except (CatalogError, ReleaseResolutionError) as error:
        exit_code = write_input_error(str(error))
        raise typer.Exit(code=int(exit_code))

    result = initialize_project(
        request,
        framework_release,
        policy,
        Path.cwd(),
        renderer=render_project_files,
    )
    result_payload = result.result
    if result_payload["kind"] == "compatibility_rejected":
        violations = result_payload["violations"]
        assert isinstance(violations, list)
        human_output = "\n".join(
            f"{item['code']}: {item['message']}"
            for item in violations
            if isinstance(item, dict)
        )
    elif result_payload["kind"] == "destination_conflict_rejected":
        conflicts = result_payload["destination_conflicts"]
        assert isinstance(conflicts, list)
        human_output = "Destination conflicts: " + ", ".join(
            str(path) for path in conflicts
        )
    elif result_payload["kind"] == "generation_failed":
        diagnostic = result_payload["diagnostic"]
        assert isinstance(diagnostic, dict)
        human_output = str(diagnostic["message"])
    else:
        written_paths = result_payload["written_paths"]
        assert isinstance(written_paths, list)
        human_output = "Generated project files:\n" + "\n".join(
            str(path) for path in written_paths
        )

    raise typer.Exit(
        code=int(
            write_result(result, json_output=json_output, human_output=human_output)
        )
    )


@app.command("catalog")
def catalog_command(json_output: bool = typer.Option(False, "--json")) -> None:
    """List components whose exact selections have reviewed output evidence.

    Args:
        json_output: When true, emit the schema-v1 JSON result envelope;
            otherwise emit a human-readable list or an explicit empty-catalog
            message.

    Raises:
        typer.Exit: Always, with the status returned by the shared output
            contract. Invalid bundled metadata is reported as an input error.
    """
    try:
        components = [
            component.to_dict()
            for component in load_default_compatibility_policy()
            .available_components()
            .components
        ]
    except (CatalogError, ReleaseResolutionError):
        exit_code = write_input_error("Bundled catalog metadata is invalid.")
        raise typer.Exit(code=int(exit_code))

    if components:
        human_output = "\n".join(
            f"{component['id']} ({component['kind']}) — {component['name']}"
            for component in components
        )
    else:
        human_output = (
            "No evidence-verified supported components are currently available."
        )
    result = CommandResult(
        CommandName.CATALOG,
        {"kind": "catalog", "components": components},
        ExitCode.SUCCESS,
    )
    raise typer.Exit(
        code=int(
            write_result(result, json_output=json_output, human_output=human_output)
        )
    )


def main() -> None:
    """Run the Typer application for the ``miot`` command-line interface.

    Argument parsing, command dispatch, help rendering, and process termination
    are handled by Typer.
    """
    app()
