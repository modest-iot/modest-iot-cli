"""Typer application boundary for the ``miot`` command."""

import typer

app = typer.Typer(
    name="miot",
    add_completion=False,
    no_args_is_help=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    help="Project scaffolding and verification tools for the Modest IoT ecosystem.",
)


@app.callback(invoke_without_command=True)
def root(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


def main() -> None:
    app()