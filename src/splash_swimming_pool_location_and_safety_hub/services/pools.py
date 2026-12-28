"""Pool catalogue, geographic discovery, and verification workflows."""
from __future__ import annotations

from datetime import datetime, timezone
from math import asin, cos, radians, sin, sqrt

from ..config import Settings
from ..errors import NotFoundError, ValidationError
from ..repositories.audit import AuditRepository
from ..repositories.pools import PoolRepository
from ..schemas import PoolCreate, VerificationUpdate


def haversine_km(latitude_a: float, longitude_a: float, latitude_b: float, longitude_b: float) -> float:
    """Return great-circle distance using the mean Earth radius in kilometres."""
    earth_radius_km = 6371.0088
    lat_a, lat_b = radians(latitude_a), radians(latitude_b)
    delta_lat = radians(latitude_b - latitude_a)
    delta_lon = radians(longitude_b - longitude_a)
    hav = sin(delta_lat / 2) ** 2 + cos(lat_a) * cos(lat_b) * sin(delta_lon / 2) ** 2
    return 2 * earth_radius_km * asin(sqrt(min(1.0, hav)))


def _bounding_box(latitude: float, longitude: float, radius_km: float):
    lat_delta = radius_km / 110.574
    min_lat, max_lat = max(-90.0, latitude - lat_delta), min(90.0, latitude + lat_delta)
    cosine = max(abs(cos(radians(latitude))), 0.01)
    lon_delta = min(180.0, radius_km / (111.320 * cosine))
    west, east = longitude - lon_delta, longitude + lon_delta
    crosses = west < -180 or east > 180
    return (min_lat, max_lat, (west + 360) if west < -180 else west,
            (east - 360) if east > 180 else east, crosses)


class PoolService:
    def __init__(self, pools: PoolRepository, audit: AuditRepository, settings: Settings):
        self.pools = pools
        self.audit = audit
        self.settings = settings

    def create(self, payload: PoolCreate, actor: str = "api") -> dict:
        pool = self.pools.create(payload)
        self.audit.record("pool.created", "pool", pool["id"], actor,
                          {"facility_type": pool["facility_type"], "city": pool["city"]})
        return self._with_freshness(pool)

    def get(self, pool_id: str) -> dict:
        pool = self.pools.get(pool_id)
        if pool is None:
            raise NotFoundError("Pool not found")
        return self._with_freshness(pool)

    def search(self, *, city: str | None = None, query: str | None = None,
               facility_type: str | None = None, step_free_only: bool = False,
               verified_only: bool = False, latitude: float | None = None,
               longitude: float | None = None, radius_km: float | None = None,
               limit: int = 20, offset: int = 0) -> dict:
        if (latitude is None) != (longitude is None):
            raise ValidationError("latitude and longitude must be supplied together")
        if latitude is not None and not -90 <= latitude <= 90:
            raise ValidationError("latitude must be between -90 and 90")
        if longitude is not None and not -180 <= longitude <= 180:
            raise ValidationError("longitude must be between -180 and 180")
        if radius_km is not None:
            if latitude is None or longitude is None:
                raise ValidationError("radius_km requires latitude and longitude")
            if not 0 < radius_km <= self.settings.max_search_radius_km:
                raise ValidationError(
                    f"radius_km must be greater than 0 and at most {self.settings.max_search_radius_km}"
                )
        if not 1 <= limit <= self.settings.max_page_size or offset < 0:
            raise ValidationError("invalid pagination values")
        bounds = (_bounding_box(latitude, longitude, radius_km)
                  if radius_km and latitude is not None and longitude is not None else None)
        results = self.pools.search(city=city, query=query, facility_type=facility_type,
                                    step_free_only=step_free_only, bounds=bounds)
        items = []
        for item in results:
            pool = self._with_freshness(item)
            if verified_only and not pool["verification_current"]:
                continue
            if latitude is not None and longitude is not None:
                distance = haversine_km(latitude, longitude, pool["latitude"], pool["longitude"])
                if radius_km is not None and distance > radius_km:
                    continue
                pool["distance_km"] = round(distance, 2)
            items.append(pool)
        if latitude is not None and longitude is not None:
            items.sort(key=lambda item: (item["distance_km"], item["name"].casefold()))
        total = len(items)
        return {"items": items[offset:offset + limit], "total": total, "limit": limit, "offset": offset}

    def update_verification(self, pool_id: str, update: VerificationUpdate, actor: str = "api") -> dict:
        if self.pools.get(pool_id) is None:
            raise NotFoundError("Pool not found")
        verified_at = datetime.now(timezone.utc).isoformat() if update.status == "verified" else None
        pool = self.pools.update_verification(pool_id, status=update.status, source=update.source,
                                             notes=update.notes, verified_at=verified_at)
        self.audit.record("pool.verification_updated", "pool", pool_id, actor,
                          {"status": update.status, "source": update.source})
        return self._with_freshness(pool)

    def safety_information(self, pool_id: str) -> dict:
        pool = self.get(pool_id)
        return {
            "pool_id": pool_id,
            "published_information": pool["safety"],
            "verification_status": pool["verification_status"],
            "verification_current": pool["verification_current"],
            "advisory": "This is operator-published information, not an independent inspection or a guarantee of safety. Confirm current conditions with the facility before swimming.",
        }

    def _with_freshness(self, pool: dict) -> dict:
        verified_at = pool.get("verified_at")
        current = False
        age_days = None
        if pool["verification_status"] == "verified" and verified_at:
            timestamp = datetime.fromisoformat(verified_at)
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            age_seconds = (datetime.now(timezone.utc) - timestamp).total_seconds()
            age_days = max(0, int(age_seconds // 86400))
            current = 0 <= age_seconds <= self.settings.verification_ttl_days * 86400
        return {**pool, "verification_current": current, "verification_age_days": age_days}
