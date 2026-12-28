"""Session scheduling and capacity-safe reservation workflows."""
from datetime import datetime, timezone

from ..errors import ValidationError
from ..repositories.audit import AuditRepository
from ..repositories.pools import PoolRepository
from ..repositories.sessions import SessionRepository
from ..schemas import ReservationCreate, SessionCreate


class SessionService:
    def __init__(self, sessions: SessionRepository, pools: PoolRepository, audit: AuditRepository):
        self.sessions = sessions
        self.pools = pools
        self.audit = audit

    def create(self, pool_id: str, payload: SessionCreate, actor: str = "api") -> dict:
        if payload.starts_at <= datetime.now(timezone.utc):
            raise ValidationError("session start time must be in the future")
        session = self.sessions.create(pool_id, payload)
        self.audit.record("session.created", "session", session["id"], actor,
                          {"pool_id": pool_id, "capacity": payload.capacity})
        return self._with_availability(session)

    def list_for_pool(self, pool_id: str) -> list[dict]:
        if self.pools.get(pool_id) is None:
            from ..errors import NotFoundError
            raise NotFoundError("Pool not found")
        return [self._with_availability(item) for item in self.sessions.list_for_pool(pool_id)]

    def reserve(self, session_id: str, payload: ReservationCreate, actor: str = "api") -> dict:
        reservation = self.sessions.reserve(session_id, payload.seats)
        self.audit.record("session.reserved", "reservation", reservation["id"], actor,
                          {"session_id": session_id, "seats": payload.seats})
        return reservation

    def cancel(self, reservation_id: str, actor: str = "api") -> dict:
        reservation = self.sessions.cancel(reservation_id)
        self.audit.record("reservation.cancelled", "reservation", reservation_id, actor,
                          {"session_id": reservation["session_id"], "seats": reservation["seats"]})
        return reservation

    @staticmethod
    def _with_availability(session: dict) -> dict:
        return {**session, "available_seats": session["capacity"] - session["reserved_seats"]}
