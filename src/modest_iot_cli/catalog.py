"""Validate versioned component and board metadata.

The schema types in this module normalize JSON-compatible metadata into
immutable records for catalog display and compatibility decisions. Metadata
validation does not by itself establish that a target is supported; that
requires exact reviewed support evidence in the compatibility layer.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

EDITIONS = frozenset({"arduino", "esp_idf"})
BUILD_INTEGRATIONS = frozenset({"arduino_cli", "platformio", "esp_idf", "cmake"})
COMPONENT_KINDS = frozenset({"sensor", "actuator", "connectivity"})
CONFIGURATION_TYPES = frozenset({"string", "integer", "number", "boolean"})


class CatalogError(ValueError):
    """Raised when catalog or board-profile metadata violates its schema."""


def _object(value: object, name: str) -> Mapping[str, object]:
    """Require a mapping with string keys.

    Args:
        value: Candidate value from decoded metadata.
        name: Field name used to identify validation failures.

    Returns:
        The input mapping when it has string keys.

    Raises:
        CatalogError: If the value is not a mapping or has a non-string key.
    """
    if not isinstance(value, Mapping) or any(not isinstance(key, str) for key in value):
        raise CatalogError(f"{name} must be an object with string keys.")
    return value


def _required_string(value: object, name: str) -> str:
    """Require a non-empty string while preserving its original contents.

    Args:
        value: Candidate field value.
        name: Field name used in the validation error.

    Returns:
        The validated string.

    Raises:
        CatalogError: If the value is not a string or contains only whitespace.
    """
    if not isinstance(value, str) or not value.strip():
        raise CatalogError(f"{name} must be a non-empty string.")
    return value


def _identifier(value: object, name: str, *, allow_equals: bool = True) -> str:
    """Validate an identifier, optionally disallowing the configuration delimiter.

    Args:
        value: Candidate identifier.
        name: Field name used in validation errors.
        allow_equals: Whether the identifier may contain ``=``.

    Returns:
        The validated identifier.

    Raises:
        CatalogError: If the value is not a non-empty string or contains a
            forbidden ``=`` character.
    """
    result = _required_string(value, name)
    if not allow_equals and "=" in result:
        raise CatalogError(f"{name} must not contain '='.")
    return result


def _string_list(
    value: object,
    name: str,
    allowed: frozenset[str] | None = None,
) -> tuple[str, ...]:
    """Validate a unique array of strings and return it in stable order.

    Args:
        value: Candidate JSON array.
        name: Field name used in validation errors.
        allowed: Optional set of permitted values.

    Returns:
        The values as a sorted tuple.

    Raises:
        CatalogError: If the value is not an array of unique non-empty strings
            or contains a value outside ``allowed``.
    """
    if not isinstance(value, list):
        raise CatalogError(f"{name} must be an array.")
    values = tuple(_required_string(item, name) for item in value)
    if len(set(values)) != len(values):
        raise CatalogError(f"{name} must not contain duplicates.")
    if allowed is not None and any(item not in allowed for item in values):
        raise CatalogError(f"{name} contains an unsupported value.")
    return tuple(sorted(values))


def _scalar_matches(value: object, value_type: str) -> bool:
    """Return whether a value has the exact scalar type required by metadata.

    Boolean values are not accepted as integers or numbers, because Python's
    ``bool`` type is a subclass of ``int``.

    Args:
        value: Candidate configuration value.
        value_type: Schema type name.

    Returns:
        ``True`` when the value satisfies the declared type, otherwise
        ``False``.
    """
    if value_type == "string":
        return isinstance(value, str)
    if value_type == "integer":
        return type(value) is int
    if value_type == "number":
        return type(value) is int or (type(value) is float and math.isfinite(value))
    if value_type == "boolean":
        return type(value) is bool
    return False


@dataclass(frozen=True, slots=True)
class MetadataReference:
    """Provenance reference for framework APIs or component metadata.

    Attributes:
        source: Publisher, repository, or other origin of the cited material.
        version: Version of the cited material used for the evidence.
        reference: Locator or identifier for the specific source material.
    """

    source: str
    version: str
    reference: str

    @classmethod
    def from_mapping(
        cls, value: object, name: str = "metadata reference"
    ) -> MetadataReference:
        """Validate and parse the three required provenance fields.

        Args:
            value: Mapping containing ``source``, ``version``, and
                ``reference`` string fields.
            name: Context label used in validation errors.

        Returns:
            A validated provenance reference.

        Raises:
            CatalogError: If the value or any required field is invalid.
        """
        mapping = _object(value, name)
        return cls(
            _required_string(mapping.get("source"), f"{name}.source"),
            _required_string(mapping.get("version"), f"{name}.version"),
            _required_string(mapping.get("reference"), f"{name}.reference"),
        )

    def to_dict(self) -> dict[str, str]:
        """Return the reference in its schema-v1 JSON representation.

        Returns:
            A new dictionary with the ``source``, ``version``, and
            ``reference`` fields.
        """
        return {
            "source": self.source,
            "version": self.version,
            "reference": self.reference,
        }


@dataclass(frozen=True, slots=True)
class Component:
    """Validated schema-v1 component metadata, not a hardware qualification claim.

    Attributes:
        id: Stable component identifier.
        name: Human-readable component name.
        kind: Component role, such as sensor, actuator, or connectivity.
        framework_release: Exact framework release represented by this record.
        component_template_id: Template binding used by project generation.
        framework_api_reference: Provenance for the framework API binding.
        evidence: Provenance for the metadata's support evidence.
        supported_editions: Editions declared by this metadata record.
        supported_build_integrations: Build integrations declared by the record.
        supported_board_ids: Board identifiers declared by the record.
        dependencies: Other component identifiers required by this component.
        configuration_schema: Typed configuration fields and their defaults.
        resource_requirements: Declared hardware resources consumed by the component.
    """

    id: str
    name: str
    kind: str
    framework_release: str
    component_template_id: str
    framework_api_reference: MetadataReference
    evidence: MetadataReference
    supported_editions: tuple[str, ...]
    supported_build_integrations: tuple[str, ...]
    supported_board_ids: tuple[str, ...]
    dependencies: tuple[str, ...]
    configuration_schema: Mapping[str, Mapping[str, object]]
    resource_requirements: tuple[Mapping[str, object], ...]

    @classmethod
    def from_mapping(cls, value: object) -> Component:
        """Validate a component against the schema-v1 catalog contract.

        Args:
            value: Decoded metadata object for one component.

        Returns:
            The normalized immutable component record.

        Raises:
            CatalogError: If required fields, identifiers, configuration, or
                resource declarations violate the catalog schema.
        """
        mapping = _object(value, "component")
        component_id = _identifier(
            mapping.get("id"), "component.id", allow_equals=False
        )
        kind = _required_string(mapping.get("kind"), "component.kind")
        if kind not in COMPONENT_KINDS:
            raise CatalogError("component.kind is unsupported.")

        generation_binding = _object(
            mapping.get("generation_binding"), "component.generation_binding"
        )
        template_id = _required_string(
            generation_binding.get("component_template_id"),
            "component.generation_binding.component_template_id",
        )
        framework_api_reference = MetadataReference.from_mapping(
            generation_binding.get("framework_api_reference"),
            "component.generation_binding.framework_api_reference",
        )

        supported_editions = _string_list(
            mapping.get("supported_editions"), "component.supported_editions", EDITIONS
        )
        supported_integrations = _string_list(
            mapping.get("supported_build_integrations"),
            "component.supported_build_integrations",
            BUILD_INTEGRATIONS,
        )
        supported_boards = _string_list(
            mapping.get("supported_board_ids"), "component.supported_board_ids"
        )
        dependencies = _string_list(
            mapping.get("dependencies"), "component.dependencies"
        )
        if component_id in dependencies:
            raise CatalogError(
                "component.dependencies must not include the component itself."
            )

        configuration_schema = _validate_configuration_schema(
            mapping.get("configuration_schema")
        )
        resource_requirements = _validate_resource_requirements(
            mapping.get("resource_requirements"), configuration_schema
        )

        return cls(
            id=component_id,
            name=_required_string(mapping.get("name"), "component.name"),
            kind=kind,
            framework_release=_identifier(
                mapping.get("framework_release"), "component.framework_release"
            ),
            component_template_id=template_id,
            framework_api_reference=framework_api_reference,
            evidence=MetadataReference.from_mapping(
                mapping.get("evidence"), "component.evidence"
            ),
            supported_editions=supported_editions,
            supported_build_integrations=supported_integrations,
            supported_board_ids=supported_boards,
            dependencies=dependencies,
            configuration_schema=configuration_schema,
            resource_requirements=resource_requirements,
        )

    def to_dict(self) -> dict[str, object]:
        """Return the complete schema-v1 catalog entry as JSON-compatible data.

        Returns:
            A new dictionary containing this component's metadata, with tuple
            fields converted to lists and nested mappings copied.
        """
        return {
            "id": self.id,
            "name": self.name,
            "kind": self.kind,
            "framework_release": self.framework_release,
            "generation_binding": {
                "component_template_id": self.component_template_id,
                "framework_api_reference": self.framework_api_reference.to_dict(),
            },
            "evidence": self.evidence.to_dict(),
            "supported_editions": list(self.supported_editions),
            "supported_build_integrations": list(self.supported_build_integrations),
            "supported_board_ids": list(self.supported_board_ids),
            "dependencies": list(self.dependencies),
            "configuration_schema": {
                key: dict(field)
                for key, field in sorted(self.configuration_schema.items())
            },
            "resource_requirements": [
                dict(requirement) for requirement in self.resource_requirements
            ],
        }


def _validate_configuration_schema(
    value: object,
) -> dict[str, dict[str, object]]:
    """Validate a component's typed configuration field definitions.

    Each field must declare a supported scalar type, a boolean ``required``
    flag, and a type-compatible ``default_value``; ``None`` is permitted as a
    default for any declared type.

    Args:
        value: Candidate configuration-schema object.

    Returns:
        A new mapping of field names to normalized field definitions.

    Raises:
        CatalogError: If a field name or definition is malformed, uses an
            unknown type, or has an invalid default.
    """
    mapping = _object(value, "component.configuration_schema")
    validated: dict[str, dict[str, object]] = {}
    for key, definition_value in mapping.items():
        if not key.strip() or "." in key:
            raise CatalogError(
                "Configuration keys must be non-empty and must not contain '.'."
            )
        definition = _object(definition_value, f"configuration_schema.{key}")
        value_type = _required_string(
            definition.get("value_type"), f"configuration_schema.{key}.value_type"
        )
        if value_type not in CONFIGURATION_TYPES:
            raise CatalogError(f"configuration_schema.{key}.value_type is unsupported.")
        required = definition.get("required")
        if type(required) is not bool:
            raise CatalogError(
                f"configuration_schema.{key}.required must be a boolean."
            )
        if "default_value" not in definition:
            raise CatalogError(f"configuration_schema.{key}.default_value is required.")
        default_value = definition.get("default_value")
        if default_value is not None and not _scalar_matches(default_value, value_type):
            raise CatalogError(
                f"configuration_schema.{key}.default_value has the wrong type."
            )
        validated[key] = {
            "value_type": value_type,
            "required": required,
            "default_value": default_value,
        }
    return validated


def _validate_resource_requirements(
    value: object,
    configuration_schema: Mapping[str, Mapping[str, object]],
) -> tuple[Mapping[str, object], ...]:
    """Validate fixed or configuration-backed component resource claims.

    Args:
        value: Candidate array of resource requirement objects.
        configuration_schema: Validated fields that resource values may reference.

    Returns:
        Resource declarations normalized as a tuple of mappings.

    Raises:
        CatalogError: If a requirement is malformed, uses an unknown value
            kind, or references an undeclared configuration field.
    """
    if not isinstance(value, list):
        raise CatalogError("component.resource_requirements must be an array.")
    requirements: list[Mapping[str, object]] = []
    for index, requirement_value in enumerate(value):
        name = f"resource_requirements[{index}]"
        requirement = _object(requirement_value, name)
        resource = _required_string(requirement.get("resource"), f"{name}.resource")
        resource_value = _object(requirement.get("value"), f"{name}.value")
        value_kind = _required_string(resource_value.get("kind"), f"{name}.value.kind")
        if value_kind == "fixed":
            validated_value = {
                "kind": value_kind,
                "value": _required_string(
                    resource_value.get("value"), f"{name}.value.value"
                ),
            }
        elif value_kind == "configuration":
            key = _required_string(resource_value.get("key"), f"{name}.value.key")
            if key not in configuration_schema:
                raise CatalogError(
                    f"{name}.value.key must name a declared configuration field."
                )
            validated_value = {"kind": value_kind, "key": key}
        else:
            raise CatalogError(f"{name}.value.kind is unsupported.")
        requirements.append({"resource": resource, "value": validated_value})
    return tuple(requirements)


@dataclass(frozen=True, slots=True)
class BoardProfile:
    """Validated board metadata mapping canonical IDs to integration target IDs.

    Attributes:
        id: Canonical board identifier used by project selections.
        name: Human-readable board name.
        supported_editions: Framework editions declared for this board.
        build_target_ids: Mapping from build integration to its board target ID.
        wokwi_board_id: Optional simulator board identifier; this does not
            establish simulator support without matching reviewed evidence.
        evidence: Provenance for the board metadata.
    """

    id: str
    name: str
    supported_editions: tuple[str, ...]
    build_target_ids: Mapping[str, str]
    wokwi_board_id: str | None
    evidence: MetadataReference

    @classmethod
    def from_mapping(cls, value: object) -> BoardProfile:
        """Validate and parse a versioned board-profile entry.

        Args:
            value: Decoded metadata object for one board profile.

        Returns:
            A validated board profile.

        Raises:
            CatalogError: If required fields or integration target mappings
                violate the board-profile schema.
        """
        mapping = _object(value, "board profile")
        raw_targets = _object(mapping.get("build_target_ids"), "board.build_target_ids")
        targets = {
            integration: _required_string(
                target, f"board.build_target_ids.{integration}"
            )
            for integration, target in raw_targets.items()
        }
        if any(integration not in BUILD_INTEGRATIONS for integration in targets):
            raise CatalogError(
                "board.build_target_ids contains an unsupported integration."
            )
        if "wokwi_board_id" not in mapping:
            raise CatalogError("board.wokwi_board_id is required and may be null.")
        wokwi_board_id = mapping["wokwi_board_id"]
        if wokwi_board_id is not None:
            wokwi_board_id = _required_string(wokwi_board_id, "board.wokwi_board_id")
        return cls(
            id=_identifier(mapping.get("id"), "board.id"),
            name=_required_string(mapping.get("name"), "board.name"),
            supported_editions=_string_list(
                mapping.get("supported_editions"), "board.supported_editions", EDITIONS
            ),
            build_target_ids=targets,
            wokwi_board_id=wokwi_board_id,
            evidence=MetadataReference.from_mapping(
                mapping.get("evidence"), "board.evidence"
            ),
        )


@dataclass(frozen=True, slots=True)
class Catalog:
    """Deterministically ordered component metadata for one catalog version.

    Attributes:
        components: Component records sorted by identifier and framework
            release, with duplicate identifier/release pairs prohibited.
    """

    components: tuple[Component, ...]

    def __init__(self, components: list[Component] | tuple[Component, ...]) -> None:
        """Sort components and enforce unique identifier/release pairs.

        Args:
            components: Component records to include in this catalog.

        Raises:
            CatalogError: If two records share the same component identifier
                and framework release.
        """
        ordered = tuple(
            sorted(components, key=lambda item: (item.id, item.framework_release))
        )
        pairs = [(component.id, component.framework_release) for component in ordered]
        if len(pairs) != len(set(pairs)):
            raise CatalogError("Catalog contains a duplicate component/release pair.")
        object.__setattr__(self, "components", ordered)

    @classmethod
    def from_mapping(cls, value: object) -> Catalog:
        """Parse a schema-v1 catalog document.

        Args:
            value: Decoded catalog document with ``schema_version`` and
                ``components`` fields.

        Returns:
            A catalog with validated component records.

        Raises:
            CatalogError: If the document version, component array, or any
                component record is invalid.
        """
        mapping = _object(value, "catalog document")
        if (
            type(mapping.get("schema_version")) is not int
            or mapping["schema_version"] != 1
        ):
            raise CatalogError("Unsupported catalog schema version.")
        entries = mapping.get("components")
        if not isinstance(entries, list):
            raise CatalogError("catalog.components must be an array.")
        return cls([Component.from_mapping(entry) for entry in entries])


@dataclass(frozen=True, slots=True)
class BoardProfileCatalog:
    """Validated, uniquely keyed board profiles.

    Attributes:
        profiles: Board profiles sorted by canonical identifier.
    """

    profiles: tuple[BoardProfile, ...]

    @classmethod
    def from_mapping(cls, value: object) -> BoardProfileCatalog:
        """Parse a schema-v1 board-profile document.

        Args:
            value: Decoded document with ``schema_version`` and
                ``board_profiles`` fields.

        Returns:
            A catalog of board profiles sorted by identifier.

        Raises:
            CatalogError: If the document version, array, profiles, or unique
                identifier constraint is invalid.
        """
        mapping = _object(value, "board-profile document")
        if (
            type(mapping.get("schema_version")) is not int
            or mapping["schema_version"] != 1
        ):
            raise CatalogError("Unsupported board-profile schema version.")
        entries = mapping.get("board_profiles")
        if not isinstance(entries, list):
            raise CatalogError("board_profiles must be an array.")
        profiles = tuple(BoardProfile.from_mapping(entry) for entry in entries)
        ids = [profile.id for profile in profiles]
        if len(ids) != len(set(ids)):
            raise CatalogError("Board profiles contain duplicate identifiers.")
        return cls(tuple(sorted(profiles, key=lambda item: item.id)))
