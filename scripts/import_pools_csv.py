"""Validate operator-supplied pool CSV rows and optionally import them."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from splash_swimming_pool_location_and_safety_hub.config import Settings  # noqa: E402
from splash_swimming_pool_location_and_safety_hub.repositories.audit import AuditRepository  # noqa: E402
from splash_swimming_pool_location_and_safety_hub.repositories.database import Database  # noqa: E402
from splash_swimming_pool_location_and_safety_hub.repositories.pools import PoolRepository  # noqa: E402
from splash_swimming_pool_location_and_safety_hub.schemas import PoolCreate  # noqa: E402
from splash_swimming_pool_location_and_safety_hub.services.pools import PoolService  # noqa: E402


def parse_record(row: dict[str, str]) -> PoolCreate:
    """Use the API's Pydantic contract to validate every imported row."""
    indoor_value = (row.get("indoor") or "").strip().lower()
    if indoor_value not in {"", "1", "0", "true", "false", "yes", "no"}:
        raise ValueError("indoor must be blank, true/false, yes/no, or 1/0")
    return PoolCreate(
        name=row["name"], address=row["address"], city=row["city"],
        region=row.get("region") or None, country=row.get("country") or "India",
        latitude=float(row["latitude"]), longitude=float(row["longitude"]),
        facility_type=row.get("facility_type") or "other",
        indoor=None if not indoor_value else indoor_value in {"1", "true", "yes"},
        website=row.get("website") or None,
        accessibility=json.loads(row.get("accessibility_json") or "{}"),
        safety=json.loads(row.get("safety_json") or "{}"),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--database", default="data/splash.sqlite3")
    parser.add_argument("--apply", action="store_true",
                        help="persist records; without this flag the run is validation-only")
    args = parser.parse_args()
    if not args.csv_file.is_file():
        parser.error(f"CSV file does not exist: {args.csv_file}")

    required = {"name", "address", "city", "latitude", "longitude"}
    parsed: list[tuple[int, PoolCreate]] = []
    failures: list[str] = []
    with args.csv_file.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing = required - set(reader.fieldnames or [])
        if missing:
            parser.error(f"Missing required CSV columns: {', '.join(sorted(missing))}")
        for row_number, row in enumerate(reader, start=2):
            try:
                parsed.append((row_number, parse_record(row)))
            except (KeyError, ValueError, TypeError) as exc:
                failures.append(f"row {row_number}: {exc}")

    for failure in failures:
        print(f"ERROR {failure}", file=sys.stderr)
    if failures:
        print(f"Rejected: {len(failures)} row(s); nothing was imported.", file=sys.stderr)
        return 1
    if not args.apply:
        print(f"Validated {len(parsed)} row(s). No data was written; rerun with --apply.")
        return 0

    settings = Settings(database_path=args.database)
    database = Database(settings.database_path)
    database.initialize()
    service = PoolService(PoolRepository(database), AuditRepository(database), settings)
    for _row_number, payload in parsed:
        service.create(payload, actor="csv-import")
    print(f"Imported {len(parsed)} pool record(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
