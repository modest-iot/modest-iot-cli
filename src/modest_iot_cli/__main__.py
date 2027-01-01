"""Run the ``miot`` command when the package is invoked as a module.

This module delegates argument parsing and command execution to
``modest_iot_cli.cli.main`` so module and console-script invocation share the
same behavior.
"""

from .cli import main

main()
