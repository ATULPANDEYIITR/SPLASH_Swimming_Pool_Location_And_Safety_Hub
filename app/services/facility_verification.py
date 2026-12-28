"""Verification contract re-exported from the validated SPLASH domain."""
from splash_swimming_pool_location_and_safety_hub.schemas import VerificationUpdate
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService

__all__ = ["PoolService", "VerificationUpdate"]
