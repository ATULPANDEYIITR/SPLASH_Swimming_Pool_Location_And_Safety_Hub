"""Transactional session and reservation persistence."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from ..errors import ConflictError, NotFoundError
from ..schemas import SessionCreate
from .database import Database


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionRepository:
    def __init__(self, database: Database):
        self.database = database

    def create(self, pool_id: str, payload: SessionCreate) -> dict:
        session_id = str(uuid4())
        with self.database.connect() as connection:
            exists = connection.execute("SELECT 1 FROM pools WHERE id = ?", (pool_id,)).fetchone()
            if not exists:
                raise NotFoundError("Pool not found")
            connection.execute(
                """INSERT INTO pool_sessions
                   (id, pool_id, label, starts_at, ends_at, capacity, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (session_id, pool_id, payload.label, payload.starts_at.isoformat(),
                 payload.ends_at.isoformat(), payload.capacity, _now()),
            )
        return self.get(session_id)

    def get(self, session_id: str) -> dict | None:
        with self.database.connect() as connection:
            row = connection.execute("SELECT * FROM pool_sessions WHERE id = ?", (session_id,)).fetchone()
        return dict(row) if row else None

    def list_for_pool(self, pool_id: str) -> list[dict]:
        with self.database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM pool_sessions WHERE pool_id = ? ORDER BY starts_at, id", (pool_id,)
            ).fetchall()
        return [dict(row) for row in rows]

    def reserve(self, session_id: str, seats: int) -> dict:
        reservation_id = str(uuid4())
        with self.database.connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            session = connection.execute(
                "SELECT capacity, reserved_seats, status, starts_at FROM pool_sessions WHERE id = ?",
                (session_id,),
            ).fetchone()
            if session is None:
                raise NotFoundError("Session not found")
            if session["status"] != "open":
                raise ConflictError("Session is not open for reservations")
            if datetime.fromisoformat(session["starts_at"]) <= datetime.now(timezone.utc):
                raise ConflictError("Session no longer accepts reservations")
            if session["capacity"] - session["reserved_seats"] < seats:
                raise ConflictError("Requested seats exceed remaining session capacity")
            connection.execute(
                "INSERT INTO reservations(id, session_id, seats, status, created_at) VALUES (?, ?, ?, 'active', ?)",
                (reservation_id, session_id, seats, _now()),
            )
            connection.execute(
                "UPDATE pool_sessions SET reserved_seats = reserved_seats + ? WHERE id = ?",
                (seats, session_id),
            )
            row = connection.execute("SELECT * FROM reservations WHERE id = ?", (reservation_id,)).fetchone()
            connection.commit()
        return dict(row)

    def cancel(self, reservation_id: str) -> dict:
        with self.database.connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            reservation = connection.execute(
                "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
            ).fetchone()
            if reservation is None:
                raise NotFoundError("Reservation not found")
            if reservation["status"] == "cancelled":
                raise ConflictError("Reservation has already been cancelled")
            connection.execute(
                "UPDATE reservations SET status = 'cancelled', cancelled_at = ? WHERE id = ?",
                (_now(), reservation_id),
            )
            connection.execute(
                "UPDATE pool_sessions SET reserved_seats = reserved_seats - ? WHERE id = ?",
                (reservation["seats"], reservation["session_id"]),
            )
            row = connection.execute("SELECT * FROM reservations WHERE id = ?", (reservation_id,)).fetchone()
            connection.commit()
        return dict(row)
