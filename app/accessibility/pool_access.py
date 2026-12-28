"""Reusable accessibility-profile evaluation helpers."""
from __future__ import annotations

ACCESSIBILITY_FIELDS = (
    "step_free_entry", "pool_lift", "ramp_entry", "accessible_changing_room",
    "accessible_toilet", "accessible_parking", "staff_assistance",
)


def supported_access_features(profile: dict) -> list[str]:
    """Return positively reported features; unknown values are never treated as yes."""
    if not isinstance(profile, dict):
        raise ValueError("profile must be a mapping")
    unknown = set(profile) - set(ACCESSIBILITY_FIELDS) - {"notes"}
    if unknown:
        raise ValueError(f"unsupported accessibility fields: {', '.join(sorted(unknown))}")
    for key, value in profile.items():
        if key in ACCESSIBILITY_FIELDS and value not in (True, False, None):
            raise ValueError(f"{key} must be true, false, or unknown")
    return [key for key in ACCESSIBILITY_FIELDS if profile.get(key) is True]


def meets_access_requirements(profile: dict, required_features: list[str]) -> bool:
    """Check that every requested feature is explicitly reported as available."""
    unknown = set(required_features) - set(ACCESSIBILITY_FIELDS)
    if unknown:
        raise ValueError(f"unsupported required features: {', '.join(sorted(unknown))}")
    available = set(supported_access_features(profile))
    return set(required_features).issubset(available)
