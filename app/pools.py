"""Compatibility exports for the persisted pool catalogue."""
from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService

__all__ = ["PoolCreate", "PoolService"]
