"""Constant-time shared-key authentication for single-operator deployments."""
from __future__ import annotations

import hmac


def valid_api_key(provided: str | None, configured: str | None) -> bool:
    """Allow keyless local development; compare configured keys in constant time."""
    if configured is None:
        return True
    if provided is None:
        return False
    return hmac.compare_digest(provided.encode("utf-8"), configured.encode("utf-8"))
