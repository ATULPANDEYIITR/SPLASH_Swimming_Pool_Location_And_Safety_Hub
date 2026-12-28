"""Append-only audit event persistence."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from .database import Database


class AuditRepository:
    def __init__(self, database: Database):
        self.database = database

    def record(self, event_type: str, resource_type: str, resource_id: str,
               actor: str = "system", metadata: dict | None = None) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """INSERT INTO audit_events(event_type, resource_type, resource_id, actor, metadata_json, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (event_type, resource_type, resource_id, actor,
                 json.dumps(metadata or {}, sort_keys=True, separators=(",", ":")),
                 datetime.now(timezone.utc).isoformat()),
            )

    def list_recent(self, limit: int = 50) -> list[dict]:
        with self.database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM audit_events ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        events = []
        for row in rows:
            item = dict(row)
            item["metadata"] = json.loads(item.pop("metadata_json"))
            events.append(item)
        return events
