"""Resolve framework editions to exact releases from installed metadata.

Release resolution is intentionally explicit: a missing edition mapping is
an error rather than an invitation to select a latest or inferred release.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files
from typing import Mapping

from .catalog import EDITIONS


class ReleaseResolutionError(ValueError):
    """Raised when release metadata is invalid or an edition has no exact mapping."""


@dataclass(frozen=True, slots=True)
class FrameworkReleaseMap:
    """Validated schema-v1 mapping from editions to exact framework releases.

    Attributes:
        releases: Mapping from recognized framework edition identifiers to
            exact release identifiers.
    """

    releases: Mapping[str, str]

    @classmethod
    def from_mapping(cls, value: object) -> FrameworkReleaseMap:
        """Validate the schema version and edition-to-release mappings.

        Args:
            value: Decoded JSON object with ``schema_version`` and ``releases``.

        Returns:
            A release map containing only recognized editions and non-empty
            exact release identifiers.

        Raises:
            ReleaseResolutionError: If the document is malformed, uses an
                unsupported schema version or edition, or contains an invalid
                release identifier.
        """
        if not isinstance(value, Mapping):
            raise ReleaseResolutionError(
                "Framework release metadata must be an object."
            )
        schema_version = value.get("schema_version")
        releases = value.get("releases")
        if type(schema_version) is not int or schema_version != 1:
            raise ReleaseResolutionError(
                "Unsupported framework release schema version."
            )
        if not isinstance(releases, Mapping):
            raise ReleaseResolutionError("Framework releases must be an object.")
        normalized: dict[str, str] = {}
        for edition, release in releases.items():
            if not isinstance(edition, str) or edition not in EDITIONS:
                raise ReleaseResolutionError(
                    "Framework releases contain an unsupported edition."
                )
            if not isinstance(release, str) or not release.strip():
                raise ReleaseResolutionError(
                    "Framework release identifiers must be non-empty."
                )
            normalized[edition] = release
        return cls(normalized)

    @classmethod
    def from_json(cls, source: str | bytes) -> FrameworkReleaseMap:
        """Parse and validate a JSON-encoded framework release map.

        Args:
            source: UTF-8 JSON text or bytes containing the release map.

        Returns:
            The validated release map.

        Raises:
            ReleaseResolutionError: If the source is invalid JSON or does not
                satisfy the release-map schema.
        """
        try:
            value = json.loads(source)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as error:
            raise ReleaseResolutionError(
                "Framework release metadata is not valid JSON."
            ) from error
        return cls.from_mapping(value)

    def resolve(self, edition: str) -> str:
        """Return the configured exact release without guessing.

        Args:
            edition: Recognized framework edition identifier.

        Returns:
            The exact release identifier configured for ``edition``.

        Raises:
            ReleaseResolutionError: If ``edition`` is unknown or has no
                configured mapping.
        """
        if not isinstance(edition, str) or edition not in EDITIONS:
            raise ReleaseResolutionError("Unknown framework edition.")
        try:
            return self.releases[edition]
        except KeyError as error:
            raise ReleaseResolutionError(
                f"The {edition} edition has no exact framework release mapping."
            ) from error


def load_default_release_map() -> FrameworkReleaseMap:
    """Load and validate the framework release map bundled with the package.

    Returns:
        The validated default release map.

    Raises:
        ReleaseResolutionError: If the bundled resource is unavailable or
            invalid.
    """
    try:
        source = (
            files("modest_iot_cli")
            .joinpath("data/framework-releases.json")
            .read_bytes()
        )
    except OSError as error:
        raise ReleaseResolutionError(
            "Framework release metadata is unavailable."
        ) from error
    return FrameworkReleaseMap.from_json(source)
