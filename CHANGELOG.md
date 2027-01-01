# Changelog

All notable changes to Modest IoT CLI (`miot`) will be documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and releases will use [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2027-01-01

### Added

- Root-level `miot --version` and `miot -V` options that report the installed package version; release-artifact smoke checks compare both aliases with installed distribution metadata.
- `miot init` generation for the exact Arduino `v2.1.0` / Arduino CLI / DOIT ESP32 DEVKIT V1 status-indicator selection, with no-overwrite staged writes and rollback handling; other selections and IDE/simulator overlays without exact evidence remain rejected. Compilation evidence does not establish physical-device qualification.
- Tag-triggered GitHub Release automation using the ecosystem `vX.Y.Z` convention; it verifies the tagged package version, builds and smoke-tests wheel and source distributions, and attaches them with the matching changelog section.
- Ruff lint and format checks in GitHub Actions, with local contributor commands.
- Pytest AST check requiring docstrings on every package module, class, and function or method.
- Installable Typer CLI foundation with shared output and exit handling, schema-v1 project-manifest contracts, and the `miot catalog` command.
- Versioned component and board-profile metadata validation, exact framework-release resolution, and fail-closed full-selection checks; bundled JSON metadata contains only the evidence-backed status-indicator selection, with reviewed output and Arduino CLI build evidence.
- Initial project documentation for the CLI’s purpose, roadmap status, contribution process, accessibility expectations, user stories, and architectural direction.
- Contributor guidance for Conventional Commits, Semantic Versioning, and Git Flow Helper branch practices.
- GitHub Actions test workflow for Python 3.12 and 3.14 on pushes to `develop`, `main`, and `release/*`, and pull requests targeting `develop` or `main`.
- Updated the README and interface/support documentation to distinguish implemented commands from planned capabilities without claiming unverified target support.
- README branding with the product logo and roadmap, Python-version, and license badges.

### Changed

- Evolved the class diagram into synchronized implemented and planned-target views, and aligned the architecture guidance with that role.
- Expanded Python package docstrings to describe module, class, and callable behavior, including parameters, return values, exceptions, and side effects where applicable.
- Corrected project-state and ADR coverage descriptions, and aligned the provisional compatibility evidence model with exact component-set matching.
- Clarified the `0.1.0` preview status and the limited platform scope of package-install verification.
