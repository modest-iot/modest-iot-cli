"""Evaluate exact project selections against validated metadata and evidence.

The policy rejects unknown or structurally incompatible selections and only
accepts a complete edition/release/integration/board/component tuple when a
matching reviewed generated-output evidence record exists. Bundled metadata
loading is kept here so callers receive the same validated policy instance.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files
from typing import Iterable, Mapping

from .catalog import (
    BUILD_INTEGRATIONS,
    EDITIONS,
    BoardProfile,
    BoardProfileCatalog,
    Catalog,
    CatalogError,
    Component,
    MetadataReference,
)


@dataclass(frozen=True, slots=True)
class ProjectSelection:
    """Complete edition/release/integration/board/component selection to validate.

    Attributes:
        framework_edition: Selected framework edition.
        framework_release: Exact framework release identifier.
        build_integration: Selected build integration.
        board_id: Canonical board identifier.
        component_ids: Selected component identifiers; comparison is order-
            insensitive when matching evidence.
    """

    framework_edition: str
    framework_release: str
    build_integration: str
    board_id: str
    component_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CompatibilityViolation:
    """A deterministic, contract-shaped reason a project selection is rejected.

    Attributes:
        code: Stable machine-readable rejection code.
        message: Human-readable explanation of the violation.
        selection_paths: Contract paths associated with the rejected values.
    """

    code: str
    message: str
    selection_paths: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        """Return the schema-v1 violation object.

        Returns:
            A JSON-compatible mapping with the stable code, message, and
            selection paths.
        """
        return {
            "code": self.code,
            "message": self.message,
            "selection_paths": list(self.selection_paths),
        }


@dataclass(frozen=True, slots=True)
class SupportEvidence:
    """Reviewed evidence for one exact generated-output selection.

    Attributes:
        framework_edition: Edition used to generate and review the output.
        framework_release: Exact framework release used for the selection.
        build_integration: Integration used for the generated project.
        board_id: Canonical board selected for the generated project.
        component_ids: Sorted set of components represented by the evidence.
        generated_output_reference: Reviewable locator for generated output.
        evidence: Provenance for the evidence record.
    """

    framework_edition: str
    framework_release: str
    build_integration: str
    board_id: str
    component_ids: tuple[str, ...]
    generated_output_reference: str
    evidence: MetadataReference

    @classmethod
    def from_mapping(cls, value: object) -> SupportEvidence:
        """Validate the selection and provenance recorded for generated output.

        Args:
            value: Decoded support-evidence object.

        Returns:
            Validated evidence with component identifiers in stable order.

        Raises:
            CatalogError: If the selection dimensions, component list, output
                reference, or provenance fields are invalid.
        """
        if not isinstance(value, Mapping):
            raise CatalogError("support evidence must be an object.")
        edition = value.get("framework_edition")
        integration = value.get("build_integration")
        if not isinstance(edition, str) or edition not in EDITIONS:
            raise CatalogError("support evidence has an unsupported framework edition.")
        if not isinstance(integration, str) or integration not in BUILD_INTEGRATIONS:
            raise CatalogError("support evidence has an unsupported build integration.")
        component_ids = value.get("component_ids")
        if not isinstance(component_ids, list) or any(
            not isinstance(component_id, str) or not component_id.strip()
            for component_id in component_ids
        ):
            raise CatalogError(
                "support evidence component_ids must be an array of identifiers."
            )
        if len(set(component_ids)) != len(component_ids):
            raise CatalogError(
                "support evidence component_ids must not contain duplicates."
            )
        return cls(
            framework_edition=edition,
            framework_release=_non_empty_string(
                value.get("framework_release"), "support evidence framework_release"
            ),
            build_integration=integration,
            board_id=_non_empty_string(
                value.get("board_id"), "support evidence board_id"
            ),
            component_ids=tuple(sorted(component_ids)),
            generated_output_reference=_non_empty_string(
                value.get("generated_output_reference"),
                "support evidence generated_output_reference",
            ),
            evidence=MetadataReference.from_mapping(
                value.get("evidence"), "support evidence evidence"
            ),
        )

    def matches(self, selection: ProjectSelection) -> bool:
        """Return whether every declared selection dimension matches exactly.

        Args:
            selection: Complete project selection to compare.

        Returns:
            ``True`` only when edition, release, integration, board, and the
            order-insensitive component set all match.
        """
        return (
            self.framework_edition == selection.framework_edition
            and self.framework_release == selection.framework_release
            and self.build_integration == selection.build_integration
            and self.board_id == selection.board_id
            and self.component_ids == tuple(sorted(selection.component_ids))
        )


def _non_empty_string(value: object, name: str) -> str:
    """Validate a non-empty string used in support-evidence metadata.

    Args:
        value: Candidate field value.
        name: Field label used in the error message.

    Returns:
        The validated string.

    Raises:
        CatalogError: If ``value`` is not a string or contains only whitespace.
    """
    if not isinstance(value, str) or not value.strip():
        raise CatalogError(f"{name} must be a non-empty string.")
    return value


class CompatibilityPolicy:
    """Evaluate exact project selections without inferring support from candidates.

    Candidate metadata alone never establishes support. The policy requires a
    matching evidence row after checking that all selected dimensions resolve
    to compatible metadata.
    """

    def __init__(
        self,
        components: Iterable[Component],
        board_profiles: Iterable[BoardProfile],
        support_evidence: Iterable[SupportEvidence],
    ) -> None:
        """Index metadata and reject ambiguous duplicate records.

        Args:
            components: Validated component records, potentially with
                different framework releases for the same identifier.
            board_profiles: Validated board profiles keyed by canonical ID.
            support_evidence: Reviewed evidence rows for exact selections.

        Raises:
            CatalogError: If component/release, board ID, or exact evidence
                selection keys are duplicated.
        """
        self._catalog = Catalog(tuple(components))
        self._components_by_id: dict[str, tuple[Component, ...]] = {}
        for component in self._catalog.components:
            self._components_by_id.setdefault(component.id, ())
            self._components_by_id[component.id] += (component,)

        profiles = tuple(board_profiles)
        profile_ids = [profile.id for profile in profiles]
        if len(profile_ids) != len(set(profile_ids)):
            raise CatalogError("Board profiles contain duplicate identifiers.")
        self._profiles = {profile.id: profile for profile in profiles}

        evidence = tuple(support_evidence)
        evidence_keys = [
            (
                row.framework_edition,
                row.framework_release,
                row.build_integration,
                row.board_id,
                row.component_ids,
            )
            for row in evidence
        ]
        if len(evidence_keys) != len(set(evidence_keys)):
            raise CatalogError("Support evidence contains duplicate exact selections.")
        self._support_evidence = evidence

    def evaluate(
        self, selection: ProjectSelection
    ) -> tuple[CompatibilityViolation, ...]:
        """Evaluate a selection and return deterministic rejection reasons.

        Args:
            selection: Full target selection to validate.

        Returns:
            Violations sorted by code and selection path. An empty tuple means
            metadata resolves and exact reviewed generated-output evidence
            matches the complete selection; it is not a hardware qualification.
        """
        violations: list[CompatibilityViolation] = []
        structurally_resolved = True

        if selection.framework_edition not in EDITIONS:
            violations.append(
                CompatibilityViolation(
                    "unsupported_selection",
                    "The framework edition is not recognized by compatibility metadata.",
                    ("framework_edition",),
                )
            )
            structurally_resolved = False
        if selection.build_integration not in BUILD_INTEGRATIONS:
            violations.append(
                CompatibilityViolation(
                    "unsupported_selection",
                    "The build integration is not recognized by compatibility metadata.",
                    ("build_integration",),
                )
            )
            structurally_resolved = False

        profile = self._profiles.get(selection.board_id)
        if profile is None:
            violations.append(
                CompatibilityViolation(
                    "board_profile_not_found",
                    "No board profile is configured for the selected board.",
                    ("board",),
                )
            )
            structurally_resolved = False
        else:
            if selection.build_integration not in profile.build_target_ids:
                violations.append(
                    CompatibilityViolation(
                        "build_target_id_not_configured",
                        "The board profile has no target ID for the selected build integration.",
                        ("build_integration", "board"),
                    )
                )
                structurally_resolved = False
            if selection.framework_edition not in profile.supported_editions:
                violations.append(
                    CompatibilityViolation(
                        "unsupported_selection",
                        "The board profile does not declare the selected framework edition.",
                        ("framework_edition", "board"),
                    )
                )
                structurally_resolved = False

        for component_id in selection.component_ids:
            versions = self._components_by_id.get(component_id, ())
            component = next(
                (
                    item
                    for item in versions
                    if item.framework_release == selection.framework_release
                ),
                None,
            )
            if component is None:
                if versions:
                    violations.append(
                        CompatibilityViolation(
                            "unsupported_framework_release",
                            f"Component {component_id} has no metadata for the selected framework release.",
                            ("framework_release", f"components.{component_id}"),
                        )
                    )
                else:
                    violations.append(
                        CompatibilityViolation(
                            "unknown_component",
                            f"Component {component_id} is not present in the catalog.",
                            (f"components.{component_id}",),
                        )
                    )
                structurally_resolved = False
                continue

            incompatible_paths: list[str] = []
            if selection.framework_edition not in component.supported_editions:
                incompatible_paths.append("framework_edition")
            if (
                selection.build_integration
                not in component.supported_build_integrations
            ):
                incompatible_paths.append("build_integration")
            if selection.board_id not in component.supported_board_ids:
                incompatible_paths.append("board")
            if incompatible_paths:
                violations.append(
                    CompatibilityViolation(
                        "unsupported_selection",
                        f"Component {component_id} does not declare support for the full selected target.",
                        tuple(
                            sorted({f"components.{component_id}", *incompatible_paths})
                        ),
                    )
                )
                structurally_resolved = False

        if structurally_resolved and not any(
            row.matches(selection) for row in self._support_evidence
        ):
            violations.append(
                CompatibilityViolation(
                    "unsupported_selection",
                    "The exact generated-output selection has no reviewed support evidence.",
                    (
                        "framework_release",
                        "framework_edition",
                        "build_integration",
                        "board",
                        "components",
                    ),
                )
            )

        unique = {
            (violation.code, violation.message, violation.selection_paths): violation
            for violation in violations
        }
        return tuple(
            sorted(unique.values(), key=lambda item: (item.code, item.selection_paths))
        )

    def component_kind(self, component_id: str, framework_release: str) -> str | None:
        """Return the selected-release role for a component, when cataloged.

        Args:
            component_id: Catalog component identifier.
            framework_release: Exact framework release being evaluated.

        Returns:
            The component's declared role, or ``None`` if no record exists for
            this identifier and release.
        """
        return next(
            (
                component.kind
                for component in self._components_by_id.get(component_id, ())
                if component.framework_release == framework_release
            ),
            None,
        )

    def available_components(self) -> Catalog:
        """Return components present in a valid, evidence-backed selection.

        Returns:
            A deterministically ordered catalog containing only component
            records that participate in at least one exact evidence row whose
            complete selection passes this policy.
        """
        available: set[tuple[str, str]] = set()
        for evidence in self._support_evidence:
            selection = ProjectSelection(
                evidence.framework_edition,
                evidence.framework_release,
                evidence.build_integration,
                evidence.board_id,
                evidence.component_ids,
            )
            if not self.evaluate(selection):
                available.update(
                    (component_id, evidence.framework_release)
                    for component_id in evidence.component_ids
                )
        return Catalog(
            [
                component
                for component in self._catalog.components
                if (component.id, component.framework_release) in available
            ]
        )


def _read_bundled_document(name: str) -> object:
    """Read and decode one JSON document from the installed package data.

    Args:
        name: Bundled JSON file name beneath ``modest_iot_cli/data``.

    Returns:
        The decoded JSON value; schema validation is performed by the caller.

    Raises:
        CatalogError: If the resource cannot be read or contains invalid JSON.
    """
    try:
        source = (
            files("modest_iot_cli").joinpath(f"data/{name}").read_text(encoding="utf-8")
        )
        return json.loads(source)
    except (OSError, json.JSONDecodeError) as error:
        raise CatalogError(
            "Bundled compatibility metadata is unavailable or invalid."
        ) from error


def load_default_compatibility_policy() -> CompatibilityPolicy:
    """Load and validate bundled component, board, and support-evidence resources.

    Returns:
        A compatibility policy initialized with validated package metadata.

    Raises:
        CatalogError: If a bundled resource is missing, malformed, or violates
            its schema, including the verified-selection schema.
    """
    component_catalog = Catalog.from_mapping(
        _read_bundled_document("components-v1.json")
    )
    board_catalog = BoardProfileCatalog.from_mapping(
        _read_bundled_document("board-profiles-v1.json")
    )
    evidence_document = _read_bundled_document("verified-selections-v1.json")
    if not isinstance(evidence_document, Mapping):
        raise CatalogError("Verified-selection metadata must be an object.")
    if (
        type(evidence_document.get("schema_version")) is not int
        or evidence_document.get("schema_version") != 1
    ):
        raise CatalogError("Unsupported verified-selection schema version.")
    rows = evidence_document.get("selections")
    if not isinstance(rows, list):
        raise CatalogError("Verified selections must be an array.")
    support_evidence = [SupportEvidence.from_mapping(row) for row in rows]
    return CompatibilityPolicy(
        component_catalog.components, board_catalog.profiles, support_evidence
    )
