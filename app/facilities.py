"""Facility-facing compatibility exports backed by the pool domain service."""
from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService

__all__ = ["PoolCreate", "PoolService"]
