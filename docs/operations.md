# Operations Runbook

## Startup checks

- Inject the production API key from a secret manager or protected environment variable.
- Confirm `GET /health` returns `{"status":"ok","database":"ok"}`.
- Confirm the service is running as the `splash` user and `/data` maps to durable storage.
- Confirm TLS terminates at a managed reverse proxy and API-key headers are not logged.
- Verify the application version and run a catalogue read with a restricted operator credential.

## Backups

Use SQLite's online backup API instead of copying a live database file while writes may be in progress. Example commands run inside the container:

```bash
docker compose exec -T splash-api python -c "import os, sqlite3; src=sqlite3.connect(os.environ['SPLASH_DATABASE_PATH']); dst=sqlite3.connect('/tmp/splash-backup.sqlite3'); src.backup(dst); dst.close(); src.close()"
docker compose cp splash-api:/tmp/splash-backup.sqlite3 ./splash-backup.sqlite3
```

Encrypt the exported backup at rest, restrict access, and move it to an off-host backup target. Set retention only after reviewing applicable legal and operational requirements. The repository does not prescribe a retention period.

## Restore drill

1. Stop write traffic and the Compose service.
2. Preserve the existing database volume before replacing it.
3. Validate the candidate with `sqlite3 backup.sqlite3 'PRAGMA integrity_check;'`.
4. Restore the database into the mounted `/data` volume with ownership accessible to `splash`.
5. Start the service and verify health, a known pool read, and aggregate analytics.
6. Record restore duration, result, and recovery point. Repeat the drill regularly.

## Incident response

If the API key may be exposed, restrict ingress, rotate the key in the secret store, restart the service, and inspect audit events for unexpected mutations. The current audit actor does not identify a human; correlate trusted ingress logs without capturing secrets. Preserve database and relevant log snapshots for investigation.

## Monitoring boundary

`/health` is a database liveness check only. The application does not currently provide metrics export, tracing, alerting, backup verification, or a service-level objective. Add external uptime probes, resource/disk alerts, log aggregation, and backup-restore monitoring before making availability commitments.
