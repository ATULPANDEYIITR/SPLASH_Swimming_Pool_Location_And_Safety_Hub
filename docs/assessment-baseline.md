# Baseline Repository Assessment

**Assessment point:** 28 December 2026  
**Inspected reference:** default branch `main`, commit `a916de14dc75479866ac9294f57aebff9f0cb8fb`.

## Repository state

The default branch contained one initial commit, 23 tracked tree entries, one Python CI workflow, and no pull requests returned by the repository query. The GitHub repository metadata reported a very small initial repository (size 5 KB). The tracked code was primarily a scaffold. There was no evidence of a deployed frontend, production database, external API integration, live pool catalogue, or production runtime.

## Existing capabilities

- Python package metadata and a `src/` package with a generic `ProjectRecord` and in-memory `ProjectService`.
- Framework-neutral `create_record` and `get_record` functions.
- Small placeholder modules in `app/` for pools, facilities, sessions, accessibility, visitor patterns, verification, and session capacity.
- A single basic pytest workflow.
- A short architecture note, README, MIT license, and two small tests.

The `app/` domain modules only exposed a generic mapping-copy validation and a health-check response. Their presence did not imply implementation of the named business capabilities.

## Defects and gaps found

1. **Packaging blocker:** the original `pyproject.toml` contained a UTF-8 BOM. GitHub Actions failed at editable package installation with `tomllib.TOMLDecodeError: Invalid statement (at line 1, column 1)`; pytest was skipped.
2. **No persistence:** domain records existed only in process memory and disappeared on restart.
3. **No real pool model:** no address/coordinate contracts, accessibility profile, published safety fields, source records, or verification status.
4. **No discovery logic:** there were no search filters, radius calculations, geospatial query boundaries, or pagination.
5. **No session business rules:** no session schedule, inventory, reservation, cancellation, or concurrency protection.
6. **No application API server:** no HTTP framework, route registration, error mapping, or service lifecycle.
7. **No identity boundary:** no authentication or authorization controls.
8. **No auditability:** no persisted record of changes or operator/source attribution.
9. **No operational analytics:** no pool supply, verification, session, or capacity metrics.
10. **No durable schema:** no SQL schema, migration runner, indexes, or relational constraints.
11. **Test structure issue:** `tests/test_pools.py` was a directory containing a README, not an executable test module.
12. **Minimal CI:** Python 3.12 only, no coverage gate, lint/format, dependency audit, static security scan, or container build.
13. **Deployment gap:** no Dockerfile, Compose service, healthcheck, non-root runtime, or data volume.
14. **Documentation gap:** README had malformed references and described persistence, auth, and audit as future work.

## Scope and assumptions for this branch

The repository was Python-only, so the implementation follows that stack rather than introducing an unrelated frontend. SQLite is a transparent single-host persistence baseline; it is not presented as a multi-region or high-write database. The app stores no real pool dataset and invents no operators or facility inspection records. Safety and accessibility facts are explicitly operator-published data, not independent certifications.

## Baseline test status

The only GitHub Actions run for the initial commit failed during `pip install -e ".[dev]"` because of the TOML BOM. The pytest step was skipped. This is the verified baseline result, not a claim about a local run of the original scaffold.

## Reassessment after development

The current development branch adds real application modules, tests, deployment automation, and documentation. It still needs independent CI completion, a human review, and production threat-model/privacy review. See the [roadmap](roadmap.md) and [security boundaries](security.md).
