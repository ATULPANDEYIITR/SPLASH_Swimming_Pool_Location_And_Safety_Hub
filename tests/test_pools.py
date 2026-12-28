"""Pool service query edge cases and absence semantics."""
import pytest

from splash_swimming_pool_location_and_safety_hub.errors import NotFoundError, ValidationError
from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService


def payload():
    return PoolCreate(
        name="Test Pool", address="1 Test Road", city="Lucknow",
        latitude=26.85, longitude=80.95,
    )


def test_unverified_pool_is_not_in_verified_only_results(services):
    service: PoolService = services["pool_service"]
    service.create(payload())
    result = service.search(verified_only=True)
    assert result["total"] == 0
    assert result["items"] == []


def test_geographic_query_requires_coordinate_pair(services):
    with pytest.raises(ValidationError):
        services["pool_service"].search(latitude=26.85)


def test_radius_requires_coordinates_and_respects_limit(services):
    with pytest.raises(ValidationError):
        services["pool_service"].search(radius_km=5)
    with pytest.raises(ValidationError):
        services["pool_service"].search(latitude=26.85, longitude=80.95, radius_km=900)


def test_unknown_pool_raises_domain_not_found(services):
    with pytest.raises(NotFoundError):
        services["pool_service"].get("missing-pool")
