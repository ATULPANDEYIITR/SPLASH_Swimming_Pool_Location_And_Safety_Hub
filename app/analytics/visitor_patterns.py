"""Privacy-first facility supply analytics; no visitor-level tracking is collected."""


def summarise_pool_supply(pool_records: list[dict]) -> dict:
    """Summarise a supplied pool catalogue without retaining personal identifiers."""
    if not isinstance(pool_records, list):
        raise ValueError("pool_records must be a list")
    by_city: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for record in pool_records:
        if not isinstance(record, dict):
            raise ValueError("every pool record must be a mapping")
        city = str(record.get("city") or "Unknown")
        facility_type = str(record.get("facility_type") or "other")
        by_city[city] = by_city.get(city, 0) + 1
        by_type[facility_type] = by_type.get(facility_type, 0) + 1
    return {"total_pools": len(pool_records), "pools_by_city": dict(sorted(by_city.items())),
            "pools_by_type": dict(sorted(by_type.items()))}
