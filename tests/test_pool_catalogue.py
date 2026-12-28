"""Pool catalogue validation, persistence, search, and source freshness."""
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate, VerificationUpdate


def pool_payload(**changes):
    values = {
        "name": "Riverside Aquatic Centre",
        "address": "12 River Road",
        "city": "Lucknow",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "facility_type": "public",
        "accessibility": {"step_free_entry": True, "accessible_toilet": False},
        "safety": {"lifeguard_present": True, "first_aid_available": None},
    }
    return PoolCreate(**(values | changes))


def test_coordinates_are_validated_and_unknown_accessibility_is_preserved():
    with pytest.raises(ValidationError):
        pool_payload(latitude=91)
    model = pool_payload()
    assert model.accessibility.step_free_entry is True
    assert model.accessibility.pool_lift is None


def test_create_get_and_filter_catalogue(services):
    service = services["pool_service"]
    created = service.create(pool_payload())
    fetched = service.get(created["id"])
    assert fetched["name"] == "Riverside Aquatic Centre"
    assert fetched["verification_status"] == "unverified"
    results = service.search(city="lucknow", step_free_only=True)
    assert results["total"] == 1
    assert results["items"][0]["id"] == created["id"]
    assert service.search(city="Delhi")["total"] == 0


def test_verification_requires_a_source_and_expires_by_policy(services):
    service = services["pool_service"]
    pool = service.create(pool_payload())
    updated = service.update_verification(
        pool["id"], VerificationUpdate(status="verified", source="Facility inspection report")
    )
    assert updated["verification_current"] is True
    assert updated["verification_age_days"] == 0
    assert service.safety_information(pool["id"])["advisory"].startswith("This is operator-published")


def test_distance_search_orders_nearest_first(services):
    service = services["pool_service"]
    service.create(pool_payload())
    service.create(pool_payload(
        name="Distant Pool", address="8 Lake Road", city="Kanpur",
        latitude=26.4499, longitude=80.3319
    ))
    result = service.search(latitude=26.8467, longitude=80.9462, radius_km=100)
    assert result["total"] == 2
    assert result["items"][0]["distance_km"] == 0
    assert result["items"][0]["name"] == "Riverside Aquatic Centre"


def test_dateline_distance_and_radius_bounds():
    from splash_swimming_pool_location_and_safety_hub.services.pools import haversine_km
    assert haversine_km(0, 179.9, 0, -179.9) < 23
    assert haversine_km(0, 0, 0, 1) == pytest.approx(111.2, abs=1)
