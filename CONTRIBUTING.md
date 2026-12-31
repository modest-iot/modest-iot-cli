# Contributing

Thank you for your interest in Modest IoT CLI (`miot`). Contributions can help shape the tool and make the Modest IoT ecosystem more approachable.

## Current project state

This repository is an early scaffold. It does not yet contain an installable Python package, a working `miot` command, automated tests, or CI checks. Initial package metadata and dependency constraints are declared in `pyproject.toml`; the current `main.py` is an IDE sample, not the CLI entry point. Please do not assume that planned commands or test instructions are already available.

At this stage, documentation, user research, and carefully scoped design proposals are especially useful. If you want to propose a feature or a substantial architectural change, open or discuss an issue first so the direction can be agreed before implementation.

## How to contribute

1. Check the README and the relevant [user stories](docs/user-stories.md) and [ADRs](docs/adrs.md) to understand the intended scope.
2. For a substantial change, describe the user problem, the proposed behavior, and relevant alternatives in an issue or discussion before starting work.
3. Make a focused change on a branch. Avoid combining unrelated cleanup with feature work.
4. Update documentation when changing user-facing behavior, output, or supported project types.
5. Add automated tests when executable behavior is introduced or changed. Include normal cases, invalid input, and platform-specific behavior where relevant.
6. Open a pull request with a concise summary, motivation, and verification details.

## Code documentation

Use Python's [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/) for code documentation. Write docstrings for public modules, classes, and functions where they clarify purpose or usage; use triple double quotes and follow PEP 257's summary-line and multi-line formatting guidance. Keep comments focused on implementation details rather than repeating API documentation.

## Commits, versions, and Git Flow

Use [Conventional Commits](https://www.conventionalcommits.org/) for commit messages:

```text
<type>[optional scope][!]: <description>
```

Use a concise description of the change. Common types include `feat` for a feature, `fix` for a bug fix, `docs` for documentation, `test` for tests, `refactor` for behavior-preserving code changes, and `chore` for maintenance. For example: `feat(scaffolding): add project template selection` or `docs: clarify the project status`. Mark a breaking change with `!` (for example, `feat(config)!: replace the config format`) and explain it in a `BREAKING CHANGE:` footer.

Use [Semantic Versioning](https://semver.org/) for releases, in `MAJOR.MINOR.PATCH` order. A backward-compatible feature (`feat`) indicates a minor release; a backward-compatible bug fix (`fix`) indicates a patch release; a breaking change indicates a major release. Other commit types do not by themselves require a version bump. Keep the changelog aligned with [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and only list shipped changes in a release. This project has not published a release yet, so do not imply that a version is already supported.

Use Git Flow Helper for Git Flow branch operations, following these branch roles and routes:

- `main` contains released code; `develop` is the integration branch.
- Start `feature/<description>` and `bugfix/<description>` branches from `develop`, then finish them back into `develop`.
- Start `release/<version>` branches from `develop`; finish releases into both `main` and `develop`, and tag the release on `main`.
- Start `hotfix/<description>` branches from `main`; finish hotfixes into both `main` and `develop`.

Use the helper’s corresponding start/finish operations rather than bypassing these routes. If its configured branch names or behavior differ, confirm the project configuration with a maintainer before starting or finishing a flow branch.

## Development and verification

There is currently no supported setup or test command. Until supported setup instructions and a test configuration are established, contributors should limit claims of verification to checks that actually exist and can be run. Do not report the sample `main.py` as a working CLI check.

The [implementation-facing test plan](docs/test-plan.md) maps product acceptance criteria to planned test levels, fixtures, and release gates. It is guidance for future implementation, not a runnable test suite or a test command.

When implementation begins, the repository should document reproducible setup, test, lint, and formatting commands here. The declared direction is Python 3.12+ with Typer and Jinja2; dependency compatibility still needs validation as implementation proceeds. Python code documentation follows PEP 257.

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