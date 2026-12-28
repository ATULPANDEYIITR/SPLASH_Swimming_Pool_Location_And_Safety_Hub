"""Aggregate operational metrics without visitor-level tracking data."""
from .database import Database


class AnalyticsRepository:
    def __init__(self, database: Database):
        self.database = database

    def summary(self) -> dict:
        with self.database.connect() as connection:
            pool_counts = connection.execute(
                """SELECT COUNT(*) AS total,
                   SUM(CASE WHEN verification_status = 'verified' THEN 1 ELSE 0 END) AS verified,
                   SUM(CASE WHEN verification_status = 'pending' THEN 1 ELSE 0 END) AS pending
                   FROM pools"""
            ).fetchone()
            session_counts = connection.execute(
                """SELECT COUNT(*) AS total,
                   COALESCE(SUM(reserved_seats), 0) AS reserved,
                   COALESCE(SUM(capacity), 0) AS capacity
                   FROM pool_sessions WHERE status = 'open'"""
            ).fetchone()
            reservation_count = connection.execute(
                "SELECT COUNT(*) FROM reservations WHERE status = 'active'"
            ).fetchone()[0]
        return {
            "pools": {"total": pool_counts["total"], "verified": pool_counts["verified"] or 0,
                      "pending_verification": pool_counts["pending"] or 0},
            "sessions": {"open": session_counts["total"], "reserved_seats": session_counts["reserved"],
                         "capacity": session_counts["capacity"], "active_reservations": reservation_count},
            "seat_utilisation": (session_counts["reserved"] / session_counts["capacity"]
                                 if session_counts["capacity"] else 0.0),
        }
