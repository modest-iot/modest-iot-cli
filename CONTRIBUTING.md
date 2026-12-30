# Contributing

Thank you for your interest in Modest IoT CLI (`miot`). Contributions can help shape the tool and make the Modest IoT ecosystem more approachable.

## Current project state

This repository is an early scaffold. It does not yet contain an installable Python package, a working `miot` command, a dependency manifest, automated tests, or CI checks. The current `main.py` is an IDE sample, not the CLI entry point. Please do not assume that planned commands or test instructions are already available.

At this stage, documentation, user research, and carefully scoped design proposals are especially useful. If you want to propose a feature or a substantial architectural change, open or discuss an issue first so the direction can be agreed before implementation.

## How to contribute

1. Check the README and the relevant [user stories](docs/user-stories.md) and [ADRs](docs/adrs.md) to understand the intended scope.
2. For a substantial change, describe the user problem, the proposed behavior, and relevant alternatives in an issue or discussion before starting work.
3. Make a focused change on a branch. Avoid combining unrelated cleanup with feature work.
4. Update documentation when changing user-facing behavior, output, or supported project types.
5. Add automated tests when executable behavior is introduced or changed. Include normal cases, invalid input, and platform-specific behavior where relevant.
6. Open a pull request with a concise summary, motivation, and verification details.

## Development and verification

There is currently no supported setup or test command. Until a package manifest and test configuration are added, contributors should limit claims of verification to checks that actually exist and can be run. Do not report the sample `main.py` as a working CLI check.

When implementation begins, the repository should document reproducible setup, test, lint, and formatting commands here. Future implementation is expected to follow the project’s documented Python 3.11+ / Typer / Jinja2 direction, but no dependency versions or code conventions have yet been established by the repository.

## Pull request expectations

- Keep the change aligned with the CLI’s role as Modest IoT-specific scaffolding and verification, not a replacement for `arduino-cli`, `pio`, or `idf.py`.
- Clearly distinguish implemented behavior from roadmap intent in docs and examples.
- Include or update tests for changes to executable behavior once the test harness exists.
- Avoid committing credentials, private device data, generated artifacts, or unrelated IDE state.
- For generated-project behavior, document the inputs and expected output, including relevant failure cases.
- Be respectful and follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licensing

By submitting a contribution, you agree that it may be distributed under this project’s [Apache License 2.0](LICENSE.md), unless you and the project maintainers agree otherwise in writing.

## Questions

For project questions or proposed changes, use the project’s GitHub issue or discussion channel when available. Do not post security-sensitive details publicly; contact a project maintainer privately through an available trusted channel.