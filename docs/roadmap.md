# Prioritised Development Roadmap

The following opportunities are derived from the inspected scaffold. Status refers to the `feat/splash-production-foundation` development branch, not the untouched `main` branch.

| # | Area | Development opportunity | Status |
|---:|---|---|---|
| 1 | Packaging | Remove TOML BOM and define runtime/dev dependencies | Implemented |
| 2 | Architecture | Separate transport, domain services, repositories, and schemas | Implemented |
| 3 | Domain | Add validated pool, accessibility, and safety contracts | Implemented |
| 4 | Persistence | Add SQLite repositories, constraints, migrations, and indexes | Implemented |
| 5 | Discovery | Search by city, text, facility type, and accessibility | Implemented |
| 6 | Geospatial | Radius filtering, bounding preselection, Haversine ranking | Implemented |
| 7 | Trust | Record verification evidence, timestamp, and freshness | Implemented |
| 8 | Safety | Clearly label operator-published facts and limitations | Implemented |
| 9 | Scheduling | Add timezone-aware facility sessions | Implemented |
| 10 | Capacity | Add transactional seat reservations and cancellations | Implemented |
| 11 | Governance | Persist append-only audit events for mutations | Implemented |
| 12 | Analytics | Aggregate pool supply, capacity, and utilisation metrics | Implemented |
| 13 | API | Expose versioned HTTP endpoints and stable error mapping | Implemented |
| 14 | Security | Shared API-key enforcement and production startup gate | Implemented; RBAC pending |
| 15 | Import | Validate-first CSV catalogue import | Implemented |
| 16 | Testing | Domain, validation, concurrency, API, and compatibility tests | Implemented |
| 17 | Quality | Python matrix, coverage gate, lint/format, Bandit, pip-audit | Implemented in workflow; remote result pending |
| 18 | Delivery | Non-root Docker image and hardened Compose defaults | Implemented; image build pending |
| 19 | Operations | Environment config, database health, persistent volume, backup runbook | Implemented |
| 20 | Identity | Operator accounts, scoped tokens, and role-based authorization | Planned |
| 21 | Governance | Write audit events in the same database transaction as business mutations | Planned |
| 22 | Reliability | Idempotency keys and retry-safe reservation requests | Planned |
| 23 | Messaging | Transactional outbox for email/SMS confirmations | Planned; provider selection required |
| 24 | Data quality | Duplicate detection, provenance review, and operator correction queue | Planned |
| 25 | Map experience | Map tiles, clustering, route/accessibility overlays, and mobile UI | Planned; frontend choice required |
| 26 | Observability | Structured logs, request IDs, metrics, tracing, and alert rules | Planned |
| 27 | Scale | PostgreSQL/PostGIS migration and measured query optimisation | Planned; benchmark first |
| 28 | Resilience | Automated encrypted backups, restore tests, retention, and disaster recovery | Planned |
| 29 | Abuse prevention | Rate limiting, API-key rotation, scoped quotas, and anomaly alerts | Planned |
| 30 | Product assurance | Safety-content governance, moderation, and formal privacy/threat review | Planned |
| 31 | Data partnerships | Approved facility feeds and source freshness contracts | Planned; partner agreements required |
| 32 | Quality | Load tests, fuzzing, SAST/DAST, and API contract compatibility | Planned |

## Next milestone order

1. Complete CI and resolve any Python-matrix, security-scan, or container-build failures.
2. Decide operator identity and role boundaries before multi-tenant or public write access.
3. Make audit writes atomic with domain transactions and add idempotent reservations.
4. Add a map/search UI only after selecting a frontend stack, map provider, and accessibility requirements.
5. Benchmark a realistic catalogue and reservation workload before deciding whether SQLite should be replaced by PostgreSQL/PostGIS.
6. Add backups, restore drills, monitoring, and an explicit deployment owner before production launch.
