"""FastAPI transport adapter; business rules remain in services and repositories."""
from __future__ import annotations

from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import JSONResponse

from .config import Settings
from .errors import ConflictError, NotFoundError, ValidationError
from .repositories.analytics import AnalyticsRepository
from .repositories.audit import AuditRepository
from .repositories.database import Database
from .repositories.pools import PoolRepository
from .repositories.sessions import SessionRepository
from .schemas import PoolCreate, ReservationCreate, SessionCreate, VerificationUpdate
from .security import valid_api_key
from .services.analytics import AnalyticsService
from .services.audit import AuditService
from .services.pools import PoolService
from .services.sessions import SessionService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    settings.validate()
    database = Database(settings.database_path)
    database.initialize()
    audit_repository = AuditRepository(database)
    pool_repository = PoolRepository(database)
    session_repository = SessionRepository(database)
    pools = PoolService(pool_repository, audit_repository, settings)
    sessions = SessionService(session_repository, pool_repository, audit_repository)
    analytics = AnalyticsService(AnalyticsRepository(database))
    audit = AuditService(audit_repository)

    app = FastAPI(
        title="SPLASH Swimming Pool Location and Safety Hub",
        description=("Discover swimming facilities, inspect operator-published accessibility and safety "
                     "information, and manage session capacity. Published information is not a safety certification."),
        version="0.2.0",
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url=None,
    )
    app.state.database = database
    app.state.settings = settings

    def authenticate(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
        if not valid_api_key(x_api_key, settings.api_key):
            raise HTTPException(status_code=401, detail="Invalid or missing API key")
        return "api-key" if settings.api_key is not None else "local-development"

    @app.exception_handler(NotFoundError)
    async def not_found_handler(_request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(ConflictError)
    async def conflict_handler(_request, exc: ConflictError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(ValidationError)
    async def validation_handler(_request, exc: ValidationError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.get("/", tags=["system"])
    def root():
        return {"service": "SPLASH", "version": app.version,
                "docs": "/docs" if app.docs_url else None}

    @app.get("/health", tags=["system"])
    def health():
        try:
            healthy = database.health_check()
        except Exception:
            healthy = False
        if not healthy:
            raise HTTPException(status_code=503, detail="Database health check failed")
        return {"status": "ok", "database": "ok"}

    @app.post("/api/v1/pools", status_code=201, tags=["pools"])
    def create_pool(payload: PoolCreate, actor: str = Depends(authenticate)):
        return pools.create(payload, actor)

    @app.get("/api/v1/pools", tags=["pools"])
    def search_pools(
        city: str | None = None,
        q: str | None = Query(default=None, max_length=120),
        facility_type: Literal["public", "private", "community", "hotel", "school", "other"] | None = None,
        step_free_only: bool = False,
        verified_only: bool = False,
        latitude: float | None = Query(default=None, ge=-90, le=90),
        longitude: float | None = Query(default=None, ge=-180, le=180),
        radius_km: float | None = Query(default=None, gt=0, le=settings.max_search_radius_km),
        limit: int = Query(default=20, ge=1, le=settings.max_page_size),
        offset: int = Query(default=0, ge=0),
        _actor: str = Depends(authenticate),
    ):
        return pools.search(city=city, query=q, facility_type=facility_type,
                            step_free_only=step_free_only, verified_only=verified_only,
                            latitude=latitude, longitude=longitude, radius_km=radius_km,
                            limit=limit, offset=offset)

    @app.get("/api/v1/pools/{pool_id}", tags=["pools"])
    def get_pool(pool_id: str, _actor: str = Depends(authenticate)):
        return pools.get(pool_id)

    @app.patch("/api/v1/pools/{pool_id}/verification", tags=["verification"])
    def update_verification(pool_id: str, payload: VerificationUpdate,
                            actor: str = Depends(authenticate)):
        return pools.update_verification(pool_id, payload, actor)

    @app.get("/api/v1/pools/{pool_id}/safety", tags=["safety"])
    def safety_information(pool_id: str, _actor: str = Depends(authenticate)):
        return pools.safety_information(pool_id)

    @app.post("/api/v1/pools/{pool_id}/sessions", status_code=201, tags=["sessions"])
    def create_session(pool_id: str, payload: SessionCreate, actor: str = Depends(authenticate)):
        return sessions.create(pool_id, payload, actor)

    @app.get("/api/v1/pools/{pool_id}/sessions", tags=["sessions"])
    def list_sessions(pool_id: str, _actor: str = Depends(authenticate)):
        return {"items": sessions.list_for_pool(pool_id)}

    @app.post("/api/v1/sessions/{session_id}/reservations", status_code=201, tags=["reservations"])
    def reserve_session(session_id: str, payload: ReservationCreate,
                        actor: str = Depends(authenticate)):
        return sessions.reserve(session_id, payload, actor)

    @app.delete("/api/v1/reservations/{reservation_id}", tags=["reservations"])
    def cancel_reservation(reservation_id: str, actor: str = Depends(authenticate)):
        return sessions.cancel(reservation_id, actor)

    @app.get("/api/v1/analytics/summary", tags=["analytics"])
    def analytics_summary(_actor: str = Depends(authenticate)):
        return analytics.summary()

    @app.get("/api/v1/admin/audit-events", tags=["administration"])
    def recent_audit_events(limit: int = Query(default=50, ge=1, le=100),
                            _actor: str = Depends(authenticate)):
        return {"items": audit.recent(limit)}

    return app
