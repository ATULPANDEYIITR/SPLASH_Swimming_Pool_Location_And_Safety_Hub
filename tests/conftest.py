"""Shared isolated database fixtures."""
import pytest

from splash_swimming_pool_location_and_safety_hub.config import Settings
from splash_swimming_pool_location_and_safety_hub.repositories.audit import AuditRepository
from splash_swimming_pool_location_and_safety_hub.repositories.database import Database
from splash_swimming_pool_location_and_safety_hub.repositories.pools import PoolRepository
from splash_swimming_pool_location_and_safety_hub.repositories.sessions import SessionRepository
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService
from splash_swimming_pool_location_and_safety_hub.services.sessions import SessionService


@pytest.fixture
def database(tmp_path):
    db = Database(str(tmp_path / "splash-test.sqlite3"))
    db.initialize()
    return db


@pytest.fixture
def services(database):
    audit = AuditRepository(database)
    pools = PoolRepository(database)
    sessions = SessionRepository(database)
    return {
        "audit": audit,
        "pools": pools,
        "sessions": sessions,
        "pool_service": PoolService(pools, audit, Settings(database_path=":memory:", environment="test")),
        "session_service": SessionService(sessions, pools, audit),
    }
