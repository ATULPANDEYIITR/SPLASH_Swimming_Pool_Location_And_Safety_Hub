# Contributing

## Development environment

Use Python 3.10–3.13, create a virtual environment, and install:

```bash
python -m pip install -e ".[dev]"
```

## Checks before a pull request

```bash
ruff check .
ruff format --check .
pytest --cov --cov-report=term-missing
bandit -r src -ll
pip-audit --strict
```

## Engineering conventions

- Keep domain rules in `services/`, SQL and persistence in `repositories/`, HTTP transport in `http.py`, and request validation in `schemas.py`.
- Do not put SQL or business policy in HTTP route functions.
- Add an ordered SQL migration and tests for schema changes.
- Test invalid inputs, conflicts, missing resources, edge cases, and concurrent writes as appropriate.
- Treat unknown accessibility and safety facts as unknown, not as affirmative values.
- Do not describe operator-supplied information as independently inspected or certified.
- Do not add personal details to reservations without privacy and security review.
- Keep credentials in environment/secret stores; never commit `.env` or real facility credentials.
- Make focused commits and update API and architecture documentation when behavior changes.
