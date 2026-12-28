"""Pool catalogue persistence with indexed filters and bounding-box preselection."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from ..schemas import PoolCreate
from .database import Database


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def _decode(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["accessibility"] = json.loads(item.pop("accessibility_json"))
    item["safety"] = json.loads(item.pop("safety_json"))
    item["indoor"] = None if item["indoor"] is None else bool(item["indoor"])
    return item


class PoolRepository:
    def __init__(self, database: Database):
        self.database = database

    def create(self, payload: PoolCreate) -> dict:
        data = payload.model_dump(mode="json")
        now = _utcnow()
        pool_id = str(uuid4())
        with self.database.connect() as connection:
            connection.execute(
                """INSERT INTO pools (
                    id, name, address, city, region, country, latitude, longitude,
                    facility_type, indoor, website, accessibility_json, safety_json,
                    verification_status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'unverified', ?, ?)""",
                (
                    pool_id, data["name"], data["address"], data["city"], data["region"],
                    data["country"], data["latitude"], data["longitude"], data["facility_type"],
                    None if data["indoor"] is None else int(data["indoor"]), data["website"],
                    json.dumps(data["accessibility"], separators=(",", ":")),
                    json.dumps(data["safety"], separators=(",", ":")), now, now,
                ),
            )
        return self.get(pool_id)

    def get(self, pool_id: str) -> dict | None:
        with self.database.connect() as connection:
            row = connection.execute("SELECT * FROM pools WHERE id = ?", (pool_id,)).fetchone()
        return _decode(row) if row else None

    def search(self, *, city: str | None = None, query: str | None = None,
               facility_type: str | None = None, step_free_only: bool = False,
               bounds: tuple[float, float, float, float, bool] | None = None) -> list[dict]:
        conditions: list[str] = []
        parameters: list[object] = []
        if city:
            conditions.append("city = ? COLLATE NOCASE")
            parameters.append(city.strip())
        if query:
            conditions.append("(name LIKE ? OR address LIKE ? OR city LIKE ?) COLLATE NOCASE")
            term = f"%{query.strip()}%"
            parameters.extend((term, term, term))
        if facility_type:
            conditions.append("facility_type = ?")
            parameters.append(facility_type)
        if step_free_only:
            conditions.append("json_extract(accessibility_json, '$.step_free_entry') = 1")
        if bounds:
            min_lat, max_lat, min_lon, max_lon, crosses_dateline = bounds
            conditions.append("latitude BETWEEN ? AND ?")
            parameters.extend((min_lat, max_lat))
            if crosses_dateline:
                conditions.append("(longitude >= ? OR longitude <= ?)")
            else:
                conditions.append("longitude BETWEEN ? AND ?")
            parameters.extend((min_lon, max_lon))
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        with self.database.connect() as connection:
            rows = connection.execute(
                f"SELECT * FROM pools{where} ORDER BY name COLLATE NOCASE, id", parameters
            ).fetchall()
        return [_decode(row) for row in rows]

    def update_verification(self, pool_id: str, *, status: str, source: str,
                            notes: str | None, verified_at: str | None) -> dict | None:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """UPDATE pools SET verification_status = ?, verification_source = ?,
                   verification_notes = ?, verified_at = ?, updated_at = ? WHERE id = ?""",
                (status, source, notes, verified_at, _utcnow(), pool_id),
            )
            if cursor.rowcount == 0:
                return None
        return self.get(pool_id)
