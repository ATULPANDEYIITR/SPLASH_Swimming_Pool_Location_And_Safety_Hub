"""Capacity invariants and transactional session reservations."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest

from splash_swimming_pool_location_and_safety_hub.errors import ConflictError
from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate, ReservationCreate, SessionCreate


def create_pool(services):
    return services["pool_service"].create(PoolCreate(
        name="Community Pool", address="1 Main Street", city="Lucknow",
        latitude=26.85, longitude=80.95
    ))


def create_session(services, capacity=3):
    pool = create_pool(services)
    start = datetime.now(timezone.utc) + timedelta(days=2)
    session = services["session_service"].create(
        pool["id"],
        SessionCreate(starts_at=start, ends_at=start + timedelta(hours=1), capacity=capacity)
    )
    return session


def test_reservation_updates_capacity_and_cancellation_releases_it(services):
    session = create_session(services, capacity=3)
    reservations = services["session_service"]
    reservation = reservations.reserve(session["id"], ReservationCreate(seats=2))
    assert reservation["seats"] == 2
    cancelled = reservations.cancel(reservation["id"])
    assert cancelled["status"] == "cancelled"
    state = services["sessions"].get(session["id"])
    assert state["reserved_seats"] == 0


def test_capacity_cannot_be_exceeded(services):
    session = create_session(services, capacity=2)
    service = services["session_service"]
    service.reserve(session["id"], ReservationCreate(seats=2))
    with pytest.raises(ConflictError):
        service.reserve(session["id"], ReservationCreate(seats=1))


def test_concurrent_reservations_never_overbook(services):
    session = create_session(services, capacity=5)
    service = services["session_service"]
    def attempt(_):
        try:
            service.reserve(session["id"], ReservationCreate(seats=1))
            return True
        except ConflictError:
            return False
    with ThreadPoolExecutor(max_workers=10) as executor:
        outcomes = list(executor.map(attempt, range(10)))
    assert sum(outcomes) == 5
    assert services["sessions"].get(session["id"])["reserved_seats"] == 5
