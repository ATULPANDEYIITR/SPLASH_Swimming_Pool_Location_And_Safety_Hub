"""Backward-compatible in-memory service from the original scaffold."""
from .models import ProjectRecord


class ProjectService:
    """Small in-memory service; production domain data uses SQLite repositories."""

    def __init__(self) -> None:
        self._records: dict[str, ProjectRecord] = {}

    @staticmethod
    def _public(record: ProjectRecord) -> dict:
        return {"id": record.id, **record.data}

    def create(self, payload: dict) -> dict:
        if not isinstance(payload, dict) or not payload:
            raise ValueError("payload must be a non-empty dictionary")
        record = ProjectRecord(data=payload)
        self._records[record.id] = record
        return self._public(record)

    def get(self, record_id: str) -> dict:
        record = self._records.get(record_id)
        if record is None:
            raise KeyError(f"Record not found: {record_id}")
        return self._public(record)

    def list(self) -> list[dict]:
        return [self._public(record) for record in self._records.values()]
