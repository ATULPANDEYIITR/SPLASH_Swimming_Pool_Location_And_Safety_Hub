"""facility_verification module for SPLASH_Swimming_Pool_Location_And_Safety_Hub.

Project purpose: Helps families find public and private swimming facilities, review accessibility and published safety information, and check session availability.

This module is an extension point for the domain capability represented by
its filename. Keep business rules here and expose stable functions to the
service layer. Validate inputs at module boundaries.
"""
from __future__ import annotations

def validate_payload(payload: dict) -> dict:
    """Return a defensive copy of a non-empty mapping."""
    if not isinstance(payload, dict) or not payload:
        raise ValueError("payload must be a non-empty dictionary")
    return dict(payload)

def health_check() -> dict:
    """Return a minimal status response."""
    return {"module": "facility_verification", "status": "ok"}
