# HTTP API Reference

Base URL for local development: `http://127.0.0.1:8000`. OpenAPI docs appear at `/docs` outside production mode.

## Authentication

When `SPLASH_API_KEY` is configured, every `/api/v1/*` route requires the value in the `X-API-Key` header. `/health` is public and exposes only database health. The current scheme is one shared key; it is not end-user authentication or RBAC.

## Routes

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Database health |
| POST | `/api/v1/pools` | Create pool |
| GET | `/api/v1/pools` | Search and paginate pools |
| GET | `/api/v1/pools/{pool_id}` | Read pool |
| PATCH | `/api/v1/pools/{pool_id}/verification` | Add/update verification state and source |
| GET | `/api/v1/pools/{pool_id}/safety` | Published safety facts and advisory |
| POST | `/api/v1/pools/{pool_id}/sessions` | Schedule session |
| GET | `/api/v1/pools/{pool_id}/sessions` | List sessions |
| POST | `/api/v1/sessions/{session_id}/reservations` | Reserve seats |
| DELETE | `/api/v1/reservations/{reservation_id}` | Cancel reservation |
| GET | `/api/v1/analytics/summary` | Aggregate supply and capacity |
| GET | `/api/v1/admin/audit-events` | Recent audit events |

## Pool search parameters

- `city`: case-insensitive exact city filter.
- `q`: name/address/city substring.
- `facility_type`: public, private, community, hotel, school, or other.
- `step_free_only`, `verified_only`: boolean filters.
- `latitude`, `longitude`: supply together to compute distance and sort nearest-first.
- `radius_km`: requires both coordinates and is limited by `SPLASH_MAX_SEARCH_RADIUS_KM`.
- `limit`, `offset`: bounded pagination.

## Pool creation example

```bash
curl -X POST http://127.0.0.1:8000/api/v1/pools \
  -H 'Content-Type: application/json' \
  -H "X-API-Key: $SPLASH_API_KEY" \
  -d '{"name":"Community Aquatic Centre","address":"12 River Road","city":"Lucknow","latitude":26.8467,"longitude":80.9462,"facility_type":"public","accessibility":{"step_free_entry":true},"safety":{"lifeguard_present":true}}'
```

## Errors

| Status | Meaning |
|---:|---|
| 401 | Missing or invalid configured API key |
| 404 | Pool, session, or reservation was not found |
| 409 | Capacity exhausted, session closed/started, or reservation already cancelled |
| 422 | Request schema, parameter, or domain validation failed |
| 503 | Health check could not reach the database |

The API returns Pydantic/FastAPI validation details for malformed request bodies. Never pass API keys into query strings or logs.
