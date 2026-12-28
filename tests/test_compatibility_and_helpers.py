"""Backward-compatible module adapters and helper behavior."""
import pytest

from app.accessibility.pool_access import meets_access_requirements, supported_access_features
from app.analytics.visitor_patterns import summarise_pool_supply
from app.services.session_capacity import available_capacity
from splash_swimming_pool_location_and_safety_hub.service import ProjectService


def test_legacy_project_service_contract_is_preserved():
    service = ProjectService()
    record = service.create({"label": "legacy"})
    assert service.get(record["id"])["label"] == "legacy"
    with pytest.raises(ValueError):
        service.create({})


def test_accessibility_unknown_is_not_counted_as_available():
    profile = {"step_free_entry": True, "pool_lift": None}
    assert supported_access_features(profile) == ["step_free_entry"]
    assert meets_access_requirements(profile, ["step_free_entry"])
    assert not meets_access_requirements(profile, ["pool_lift"])


def test_capacity_calculation_rejects_invalid_values():
    assert available_capacity(12, 5) == 7
    with pytest.raises(ValueError):
        available_capacity(4, 5)


def test_supply_analytics_aggregates_city_and_type_without_visitor_data():
    result = summarise_pool_supply([
        {"city": "Lucknow", "facility_type": "public"},
        {"city": "Lucknow", "facility_type": "private"},
    ])
    assert result["total_pools"] == 2
    assert result["pools_by_city"] == {"Lucknow": 2}
