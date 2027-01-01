import json

import pytest
from typer.testing import CliRunner

from modest_iot_cli.catalog import (
    BoardProfile,
    BoardProfileCatalog,
    Catalog,
    CatalogError,
    Component,
)
from modest_iot_cli.cli import app
from modest_iot_cli.compatibility import (
    CompatibilityPolicy,
    ProjectSelection,
    SupportEvidence,
)
from modest_iot_cli.releases import (
    FrameworkReleaseMap,
    ReleaseResolutionError,
    load_default_release_map,
)

runner = CliRunner()


def reference() -> dict[str, str]:
    return {"source": "fixture", "version": "v1", "reference": "fixture-ref"}


def component_mapping(
    component_id: str = "sensor.temperature",
) -> dict[str, object]:
    return {
        "id": component_id,
        "name": "Temperature Sensor",
        "kind": "sensor",
        "framework_release": "v2.1.0",
        "generation_binding": {
            "component_template_id": "temperature-sensor-v1",
            "framework_api_reference": reference(),
        },
        "evidence": reference(),
        "supported_editions": ["arduino"],
        "supported_build_integrations": ["arduino_cli"],
        "supported_board_ids": ["board.fixture"],
        "dependencies": [],
        "configuration_schema": {
            "sample_period_ms": {
                "value_type": "integer",
                "required": True,
                "default_value": 1000,
            }
        },
        "resource_requirements": [
            {"resource": "pin", "value": {"kind": "fixed", "value": "GPIO4"}}
        ],
    }


def board_mapping() -> dict[str, object]:
    return {
        "id": "board.fixture",
        "name": "Fixture Board",
        "supported_editions": ["arduino"],
        "build_target_ids": {"arduino_cli": "esp32:esp32:fixture"},
        "wokwi_board_id": None,
        "evidence": reference(),
    }


def test_release_map_resolves_exact_release_and_rejects_missing_mapping() -> None:
    release_map = FrameworkReleaseMap.from_mapping(
        {"schema_version": 1, "releases": {"arduino": "v2.1.0"}}
    )

    assert release_map.resolve("arduino") == "v2.1.0"
    with pytest.raises(ReleaseResolutionError, match="no exact framework release"):
        release_map.resolve("esp_idf")


def test_bundled_release_map_has_only_the_documented_exact_arduino_release() -> None:
    release_map = load_default_release_map()

    assert release_map.resolve("arduino") == "v2.1.0"
    with pytest.raises(ReleaseResolutionError):
        release_map.resolve("esp_idf")


@pytest.mark.parametrize(
    "mapping",
    [
        {"schema_version": True, "releases": {"arduino": "v2.1.0"}},
        {"schema_version": 1, "releases": {"arduino": ""}},
        {"schema_version": 1, "releases": {"unknown": "v2.1.0"}},
        {"schema_version": 1, "releases": []},
    ],
)
def test_release_map_rejects_malformed_documents(mapping: object) -> None:
    with pytest.raises(ReleaseResolutionError):
        FrameworkReleaseMap.from_mapping(mapping)


def test_component_metadata_validates_and_serializes_contract_fields() -> None:
    component = Component.from_mapping(component_mapping())

    assert component.id == "sensor.temperature"
    assert component.to_dict() == component_mapping()


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value.pop("evidence"),
        lambda value: value.update(kind="connectivity-ish"),
        lambda value: value.update(id="bad=id"),
        lambda value: value.update(supported_editions=["arduino", "arduino"]),
        lambda value: value["configuration_schema"].update(
            sample_period_ms={
                "value_type": "integer",
                "required": True,
                "default_value": True,
            }
        ),
        lambda value: value.update(
            resource_requirements=[
                {
                    "resource": "pin",
                    "value": {"kind": "configuration", "key": "undeclared"},
                }
            ]
        ),
    ],
)
def test_component_metadata_rejects_invalid_shapes(mutate) -> None:
    value = component_mapping()
    mutate(value)

    with pytest.raises(CatalogError):
        Component.from_mapping(value)


def test_component_metadata_requires_nullable_default_value_field() -> None:
    value = component_mapping()
    del value["configuration_schema"]["sample_period_ms"]["default_value"]

    with pytest.raises(CatalogError, match="default_value is required"):
        Component.from_mapping(value)


def test_board_profile_validates_integration_target_metadata() -> None:
    profile = BoardProfile.from_mapping(board_mapping())

    assert profile.build_target_ids["arduino_cli"] == "esp32:esp32:fixture"
    invalid = board_mapping()
    invalid["build_target_ids"] = {"unsupported": "generic"}
    with pytest.raises(CatalogError):
        BoardProfile.from_mapping(invalid)
    missing_simulator_mapping = board_mapping()
    del missing_simulator_mapping["wokwi_board_id"]
    with pytest.raises(CatalogError, match="wokwi_board_id is required"):
        BoardProfile.from_mapping(missing_simulator_mapping)


def test_board_profile_catalog_validates_version_and_duplicate_ids() -> None:
    profile = board_mapping()
    assert (
        len(
            BoardProfileCatalog.from_mapping(
                {"schema_version": 1, "board_profiles": [profile]}
            ).profiles
        )
        == 1
    )
    with pytest.raises(CatalogError):
        BoardProfileCatalog.from_mapping(
            {"schema_version": True, "board_profiles": [profile]}
        )
    with pytest.raises(CatalogError, match="duplicate"):
        BoardProfileCatalog.from_mapping(
            {"schema_version": 1, "board_profiles": [profile, profile]}
        )


def test_catalog_is_sorted_and_rejects_duplicate_component_release_pairs() -> None:
    first = Component.from_mapping(component_mapping("z.sensor"))
    second = Component.from_mapping(component_mapping("a.sensor"))
    catalog = Catalog([first, second])

    assert [component.id for component in catalog.components] == [
        "a.sensor",
        "z.sensor",
    ]
    with pytest.raises(CatalogError, match="duplicate"):
        Catalog([first, first])


def test_compatibility_rejects_unknown_component_and_unverified_target() -> None:
    policy = CompatibilityPolicy(
        components=[Component.from_mapping(component_mapping())],
        board_profiles=[BoardProfile.from_mapping(board_mapping())],
        support_evidence=[],
    )

    unknown = policy.evaluate(
        ProjectSelection(
            "arduino", "v2.1.0", "arduino_cli", "board.fixture", ("missing",)
        )
    )
    unverified = policy.evaluate(
        ProjectSelection(
            "arduino", "v2.1.0", "arduino_cli", "board.fixture", ("sensor.temperature",)
        )
    )

    assert [violation.code for violation in unknown] == ["unknown_component"]
    assert any(violation.code == "unsupported_selection" for violation in unverified)


def test_compatibility_rejects_board_or_integration_without_mapped_target() -> None:
    policy = CompatibilityPolicy(
        components=[],
        board_profiles=[BoardProfile.from_mapping(board_mapping())],
        support_evidence=[],
    )

    violations = policy.evaluate(
        ProjectSelection("arduino", "v2.1.0", "platformio", "board.fixture", ())
    )

    assert {violation.code for violation in violations} == {
        "build_target_id_not_configured"
    }


def test_support_evidence_requires_a_complete_exact_selection() -> None:
    evidence = SupportEvidence.from_mapping(
        {
            "framework_edition": "arduino",
            "framework_release": "v2.1.0",
            "build_integration": "arduino_cli",
            "board_id": "board.fixture",
            "component_ids": ["sensor.temperature"],
            "generated_output_reference": "reviewed-output-ref",
            "evidence": reference(),
        }
    )
    policy = CompatibilityPolicy(
        components=[Component.from_mapping(component_mapping())],
        board_profiles=[BoardProfile.from_mapping(board_mapping())],
        support_evidence=[evidence],
    )

    violations = policy.evaluate(
        ProjectSelection("arduino", "v2.1.0", "arduino_cli", "board.fixture", ())
    )

    assert any(violation.code == "unsupported_selection" for violation in violations)


def test_catalog_command_lists_the_evidence_verified_component() -> None:
    result = runner.invoke(app, ["catalog", "--json"])

    assert result.exit_code == 0
    assert result.stderr == ""
    payload = json.loads(result.stdout)
    assert payload["schema_version"] == 1
    assert payload["command"] == "catalog"
    assert payload["result"]["kind"] == "catalog"
    assert [item["id"] for item in payload["result"]["components"]] == [
        "actuator.status_indicator_led"
    ]
    assert payload["result"]["components"][0]["framework_release"] == "v2.1.0"


def test_catalog_human_output_lists_the_evidence_verified_component() -> None:
    result = runner.invoke(app, ["catalog"])

    assert result.exit_code == 0
    assert result.stdout == (
        "actuator.status_indicator_led (actuator) — Status Indicator LED\n"
    )
    assert result.stderr == ""
