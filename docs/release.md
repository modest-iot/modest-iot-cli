# Release process

This document describes how a Git Flow release produces the GitHub Release for Modest IoT CLI (`miot`). The workflow follows the Modest IoT ecosystem convention: pushing a `vX.Y.Z` tag starts release verification and publishes the matching GitHub Release with the changelog section and Python distribution artifacts.

## Prepare the release

1. Complete the milestone scope on `develop` and verify its release gate.
2. Start `release/<version>` from the latest `develop` using Git Flow Helper. Make only release hardening, documentation, changelog, and version-preparation changes there.
3. Set the package version in `pyproject.toml` to the release version without the `v` prefix (for example, `0.1.0`) and add the matching `## [0.1.0] - YYYY-MM-DD` section to `CHANGELOG.md`.
4. Run the existing tests and Ruff checks on the release branch and wait for required branch CI to pass before finishing the release.

## Finish and publish

1. Finish the release into both `main` and `develop` with Git Flow Helper. The release tag must be created on `main` and use the `vX.Y.Z` form (for example, `v0.1.0`).
2. Push the tag. `.github/workflows/release.yml` runs for pushed `v*` tags, requires an exact semantic-version tag matching `pyproject.toml`, and requires a non-empty matching release section in `CHANGELOG.md`.
3. The workflow reruns pytest and Ruff, builds the wheel and source distribution, and installs each artifact in an isolated environment. It verifies both root-level version aliases (`miot --version` and `miot -V`) exactly match the installed distribution version, then smoke-tests CLI help, JSON catalog, and evidence-backed `init` generation from both artifacts.
4. On success, the workflow creates the published GitHub Release using the matching changelog section and attaches the wheel and source distribution. Review the release page and assets after the workflow completes.

The workflow does not publish to PyPI or another package registry. Do not create a tag or publish a release when a milestone gate is incomplete; fix the issue through the appropriate Git Flow route or defer the scope.
