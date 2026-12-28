"""Backward-compatible generic records for clients of the original scaffold."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass(slots=True)
class ProjectRecord:
    """Validated, timestamped record retained for the original generic API."""
    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not isinstance(self.data, dict) or not self.data:
            raise ValueError("data must be a non-empty dictionary")
        self.data = dict(self.data)
        if any(not isinstance(key, str) or not key.strip() for key in self.data):
            raise ValueError("data keys must be non-empty strings")
