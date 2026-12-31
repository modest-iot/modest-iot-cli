"""Define the Typer boundary for the ``miot`` command-line application.

Command handlers translate CLI options into application operations and use the
shared result contracts to keep output channels and process statuses
consistent. This module does not claim support for targets lacking reviewed
generated-output evidence.
"""

import typer

from .catalog import CatalogError
from .compatibility import load_default_compatibility_policy
from .contracts import CommandName, CommandResult, ExitCode, write_input_error, write_result
from .releases import ReleaseResolutionError

app = typer.Typer(
    name="miot",
    add_completion=False,
    no_args_is_help=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    help="Project scaffolding and verification tools for the Modest IoT ecosystem.",
)


@app.callback(invoke_without_command=True)
def root(ctx: typer.Context) -> None:
    """Display help when the user invokes ``miot`` without a subcommand.

    Args:
        ctx: Typer's invocation context, used to determine whether a command
            was dispatched and to render the root help text.

    Returns:
        ``None``. Help is written to standard output only when no subcommand
        was selected.
    """
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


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
            for component in load_default_compatibility_policy().available_components().components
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
        human_output = "No evidence-verified supported components are currently available."
    result = CommandResult(
        CommandName.CATALOG,
        {"kind": "catalog", "components": components},
        ExitCode.SUCCESS,
    )
    raise typer.Exit(
        code=int(write_result(result, json_output=json_output, human_output=human_output))
    )


def main() -> None:
    """Run the Typer application for the ``miot`` command-line interface.

    Argument parsing, command dispatch, help rendering, and process termination
    are handled by Typer.
    """
    app()