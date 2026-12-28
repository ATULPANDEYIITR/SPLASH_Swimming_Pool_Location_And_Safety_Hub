"""Restricted audit-event query use cases."""
from ..repositories.audit import AuditRepository


class AuditService:
    def __init__(self, audit: AuditRepository):
        self.audit = audit

    def recent(self, limit: int = 50) -> list[dict]:
        if not 1 <= limit <= 200:
            raise ValueError("limit must be between 1 and 200")
        return self.audit.list_recent(limit)
