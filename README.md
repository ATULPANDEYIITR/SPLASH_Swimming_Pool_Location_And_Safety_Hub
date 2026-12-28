# SPLASH: Swimming Pool Location and Safety Hub

SPLASH is a Python API and domain service for cataloguing swimming facilities, discovering pools by location and accessibility features, presenting operator-published safety information, tracking evidence references, and managing session capacity. It does **not** ship with a live pool dataset, independently inspect facilities, certify that a pool is safe, or connect to external booking providers.

## Delivered capabilities

- Validated pool records with coordinates, facility type, accessibility profile, and operator-published safety facts.
- Search by city, text, facility type, step-free access, and geographic radius.
- Source-backed verification events with timestamps and configurable freshness; stored verification and current verification are distinct.
- SQLite persistence, repeatable SQL migrations, foreign keys, indexes, and WAL for file-backed databases.
- Timezone-aware session scheduling and transaction-safe seat reservations/cancellations.
- Append-only audit events for domain mutations.
- Aggregate catalogue and capacity metrics without visitor-level tracking.
- Versioned FastAPI endpoints, shared API-key enforcement when configured, health checks, validate-first CSV import, Docker, and Compose.
- GitHub Actions CI matrix, coverage, lint/format checks, Bandit and pip-audit jobs, weekly security workflow, and Dependabot updates.

## Requirements and installation

Python 3.10 or newer is required. Docker Engine and Compose v2 are required for container deployment.

PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Linux/macOS:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

For local development, the API can run without a key. Set `SPLASH_API_KEY` to a random secret of at least 32 characters to protect all `/api/v1/*` routes. Production mode refuses to start without the key. Never commit `.env`.

```bash
python -m splash_swimming_pool_location_and_safety_hub
```

The API listens on `http://127.0.0.1:8000` by default when run locally. OpenAPI docs are available at `/docs` outside production mode. The default SQLite database is `data/splash.sqlite3`; migrations run on startup.

## API overview

When a key is configured, send it in `X-API-Key` on all `/api/v1/*` calls.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Database-backed health check; no key |
| POST | `/api/v1/pools` | Create a pool record |
| GET | `/api/v1/pools` | Search and paginate the catalogue |
| GET | `/api/v1/pools/{pool_id}` | Retrieve a pool |
| PATCH | `/api/v1/pools/{pool_id}/verification` | Record verification status and source |
| GET | `/api/v1/pools/{pool_id}/safety` | Read published safety information and advisory |
| POST | `/api/v1/pools/{pool_id}/sessions` | Create a session |
| GET | `/api/v1/pools/{pool_id}/sessions` | List a pool's sessions |
| POST | `/api/v1/sessions/{session_id}/reservations` | Reserve seats |
| DELETE | `/api/v1/reservations/{reservation_id}` | Cancel reservation and release seats |
| GET | `/api/v1/analytics/summary` | Aggregate supply and capacity metrics |
| GET | `/api/v1/admin/audit-events` | Read recent audit events |

See [API reference](docs/api.md) for parameters, error codes, and sample calls.

## Importing a pool catalogue

The CSV importer validates all rows before writing. Without `--apply`, it is a dry run. Required columns: `name,address,city,latitude,longitude`. Optional columns: `region,country,facility_type,indoor,website,accessibility_json,safety_json`.

```bash
python scripts/import_pools_csv.py ./pools.csv --database data/splash.sqlite3
python scripts/import_pools_csv.py ./pools.csv --database data/splash.sqlite3 --apply
```

Only import records supplied by a facility operator or a source you are authorised to use. Do not treat an import as evidence that a pool is currently open or safe.

## Quality checks

```bash
ruff check .
ruff format --check .
pytest --cov --cov-report=term-missing
bandit -r src -ll
pip-audit --strict
```

GitHub Actions is configured for Python 3.10–3.13, coverage, lint/format, static security, dependency audits, and a Docker build. A scheduled security workflow repeats the source and dependency scans.

## Container deployment

```bash
export SPLASH_API_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
docker compose up --build -d
docker compose ps
docker compose logs -f splash-api
```

The container runs as a non-root user, drops Linux capabilities, uses a read-only root filesystem, stores SQLite data in a named volume, and has a health check. Put a TLS-terminating reverse proxy and network controls in front of the API before public exposure. Read [deployment](docs/deployment.md) and [operations](docs/operations.md).

## Safety, privacy, and product boundaries

- Pool records and safety facts are supplied by an operator or imported by an administrator. SPLASH does not independently verify the truth of those facts.
- A `verified` status means that a source was recorded by the operator. `verification_current` is a freshness calculation, not a regulatory safety certification.
- Accessibility and safety information is descriptive and may become outdated. Confirm current conditions and suitability with the facility.
- SPLASH does not provide emergency response, drowning detection, lifeguard dispatch, medical advice, or real-time water-quality monitoring.
- Reservations store a generated identifier and seat count only. Do not add swimmer names, children's details, health data, or payment data without a separate privacy/security review.
- The current API key is a shared integration key, not per-user identity or role-based authorization.

## Architecture

The implementation lives in `src/splash_swimming_pool_location_and_safety_hub/`: schemas, services, repositories, and versioned SQL migrations. FastAPI is the HTTP adapter. The original generic in-memory `ProjectService` remains for compatibility and is not used by the pool API.

Read [baseline assessment](docs/assessment-baseline.md), [roadmap](docs/roadmap.md), [architecture](docs/architecture.md), [data model](docs/data-model.md), [security](docs/security.md), and [contributing](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
