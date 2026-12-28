# Deployment Guide

## Docker Compose deployment

1. Install Docker Engine and Compose v2.
2. Generate a dedicated API key with at least 32 random characters.
3. Inject `SPLASH_API_KEY` through a secret store or protected environment variable. Do not commit production credentials.
4. Run `docker compose up --build -d`.
5. Check `docker compose ps`, `docker compose logs -f splash-api`, and `GET /health`.

The image installs runtime dependencies only. It uses a non-root `splash` account, exposes port 8000, and stores the SQLite database under `/data`. Compose attaches a named volume, configures health checks, makes the container root filesystem read-only, mounts `/tmp` as tmpfs, drops all capabilities, and enables `no-new-privileges`.

## Reverse proxy and network

Do not expose the API directly to the public internet without TLS termination and network controls. Restrict write access to trusted operators, apply request-size/time limits, and ensure proxy/access logs do not record the `X-API-Key` header. Uvicorn's default launch disables proxy-header trust; only enable trusted proxy handling after configuring a known proxy boundary.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `SPLASH_ENV` | development | development, test, staging, production |
| `SPLASH_DATABASE_PATH` | data/splash.sqlite3 | SQLite file path |
| `SPLASH_API_KEY` | unset | Shared credential; required in production, at least 32 chars |
| `SPLASH_VERIFICATION_TTL_DAYS` | 180 | Verification freshness window |
| `SPLASH_MAX_SEARCH_RADIUS_KM` | 200 | Maximum location search radius |
| `SPLASH_MAX_PAGE_SIZE` | 100 | Maximum search page size |
| `HOST` / `PORT` | 127.0.0.1 / 8000 locally | Uvicorn bind host and port |

The container binds to all interfaces inside the container network. Host exposure is controlled by the Compose port mapping. Store the volume on durable encrypted storage and maintain verified off-host backups.

SQLite is appropriate only for a controlled single-host pilot with modest write concurrency. Consider PostgreSQL/PostGIS after workload and availability requirements are measured.
