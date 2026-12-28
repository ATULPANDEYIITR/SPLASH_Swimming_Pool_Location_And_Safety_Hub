"""HTTP contract and authentication tests."""
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from splash_swimming_pool_location_and_safety_hub.config import Settings
from splash_swimming_pool_location_and_safety_hub.http import create_app


def _payload():
    return {"name": "Central Pool", "address": "18 Main Road", "city": "Lucknow",
            "latitude": 26.8467, "longitude": 80.9462, "facility_type": "public",
            "accessibility": {"step_free_entry": True},
            "safety": {"lifeguard_present": True}}


def test_api_key_protects_domain_endpoints(tmp_path):
    app = create_app(Settings(database_path=str(tmp_path / "api.sqlite3"),
                              api_key="k" * 40))
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/pools").status_code == 401
    assert client.get("/api/v1/pools", headers={"X-API-Key": "k" * 40}).status_code == 200


def test_pool_workflow_api_and_audit(tmp_path):
    app = create_app(Settings(database_path=str(tmp_path / "api.sqlite3"),
                              api_key="s" * 40))
    client = TestClient(app)
    headers = {"X-API-Key": "s" * 40}
    response = client.post("/api/v1/pools", json=_payload(), headers=headers)
    assert response.status_code == 201
    pool_id = response.json()["id"]
    assert client.get(f"/api/v1/pools/{pool_id}", headers=headers).status_code == 200
    safety = client.get(f"/api/v1/pools/{pool_id}/safety", headers=headers).json()
    assert "not an independent inspection" in safety["advisory"]
    events = client.get("/api/v1/admin/audit-events", headers=headers).json()["items"]
    assert events[0]["event_type"] == "pool.created"


def test_api_session_reservation_workflow(tmp_path):
    app = create_app(Settings(database_path=str(tmp_path / "api.sqlite3"),
                              api_key="a" * 40))
    client = TestClient(app)
    headers = {"X-API-Key": "a" * 40}
    pool = client.post("/api/v1/pools", json=_payload(), headers=headers).json()
    now = datetime.now(timezone.utc)
    session = client.post(f"/api/v1/pools/{pool['id']}/sessions", headers=headers,
                          json={"starts_at": (now + timedelta(hours=2)).isoformat(),
                                "ends_at": (now + timedelta(hours=3)).isoformat(),
                                "capacity": 2})
    assert session.status_code == 201
    reservation = client.post(
        f"/api/v1/sessions/{session.json()['id']}/reservations",
        headers=headers, json={"seats": 2})
    assert reservation.status_code == 201
    metrics = client.get("/api/v1/analytics/summary", headers=headers).json()
    assert metrics["sessions"]["reserved_seats"] == 2


def test_production_requires_api_key(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        create_app(Settings(database_path=str(tmp_path / "prod.sqlite3"),
                            environment="production"))


def test_invalid_input_returns_422(tmp_path):
    app = create_app(Settings(database_path=str(tmp_path / "api.sqlite3")))
    response = TestClient(app).post("/api/v1/pools", json={"name": "x"})
    assert response.status_code == 422
