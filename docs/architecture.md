# Architecture

## Request and domain flow

```text
HTTP client
  -> FastAPI transport adapter (http.py)
      -> Pydantic request schemas
      -> application services
          -> domain validation and calculations
          -> repository interfaces (SQLite adapters)
              -> SQL schema and indexes
      -> append-only audit repository
```

The package root is `src/splash_swimming_pool_location_and_safety_hub/`. HTTP route functions do not own SQL or business policy. Services coordinate use cases, repositories own persistence, Pydantic schemas validate request boundaries, and versioned SQL files define the database.

## Main modules

- `config.py`: environment-backed settings and production validation.
- `schemas.py`: strict request models and timezone/coordinate/capacity constraints.
- `services/pools.py`: pool catalogue, radius discovery, source tracking, and verification freshness.
- `services/sessions.py`: session scheduling, reservations, and cancellations.
- `services/analytics.py` and `services/audit.py`: read-only aggregation and audit queries.
- `repositories/`: SQLite connections, schema migrations, pool/session persistence, audit events, and aggregate queries.
- `http.py`: versioned HTTP routes and exception-to-status mapping.
- `security.py`: constant-time shared API-key comparison.

The generic in-memory `ProjectService` and `api.py` remain for compatibility with the initial scaffold. They are not used by the pool API.

## Persistence and transactions

SQLite is used as a single-host starting point. Foreign keys are enabled per connection, file-backed databases use WAL, and a 30-second busy timeout is configured. Schema migrations are ordered SQL files tracked in `schema_migrations`.

Reservation and cancellation operations use `BEGIN IMMEDIATE` so a writer obtains the lock before reading remaining capacity. Capacity is checked and updated in one transaction. Database CHECK constraints provide a second line of defence against negative or over-capacity inventory.

Audit events are append-only records, but the current implementation records them after the domain repository transaction in a separate transaction. This leaves a narrow failure window; atomic outbox/audit integration is a roadmap item.

## Discovery

A geographic bounding box reduces candidates before precise Haversine distance filtering. Longitude wrapping handles searches that cross the antimeridian. The implementation is intended for moderate catalogue sizes; SQLite coordinate indexes are not a true geospatial index.

## Trust and safety semantics

Accessibility and safety properties are nullable. Unknown is not equivalent to false or true. A verification status records an operator action and source reference. The freshness flag is a configurable age calculation, not a certificate, inspection, or guarantee. The UI/client must preserve this distinction.

## Scaling boundary

SQLite and a single shared API key are appropriate only for a controlled single-host pilot with trusted operators. Multi-tenant access, high write concurrency, multi-region operation, user-specific audit identity, and complex geospatial workloads require a separate design (likely PostgreSQL/PostGIS plus scoped identity). Do not migrate databases solely to add technology; benchmark first.
