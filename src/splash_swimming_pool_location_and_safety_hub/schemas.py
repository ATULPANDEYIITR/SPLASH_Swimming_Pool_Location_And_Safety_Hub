"""Validated request and response contracts for the SPLASH domain."""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class AccessibilityProfile(StrictModel):
    step_free_entry: bool | None = None
    pool_lift: bool | None = None
    ramp_entry: bool | None = None
    accessible_changing_room: bool | None = None
    accessible_toilet: bool | None = None
    accessible_parking: bool | None = None
    staff_assistance: bool | None = None
    notes: str | None = Field(default=None, max_length=1000)


class SafetyProfile(StrictModel):
    """Operator-published facts only; these fields are not an independent safety rating."""
    lifeguard_present: bool | None = None
    first_aid_available: bool | None = None
    emergency_plan_published: bool | None = None
    water_quality_last_checked: datetime | None = None
    last_inspection_date: date | None = None
    notes: str | None = Field(default=None, max_length=1500)

    @field_validator("water_quality_last_checked")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("water_quality_last_checked must include a timezone")
        return value


class PoolCreate(StrictModel):
    name: str = Field(min_length=2, max_length=160)
    address: str = Field(min_length=4, max_length=300)
    city: str = Field(min_length=2, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    country: str = Field(default="India", min_length=2, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    facility_type: Literal["public", "private", "community", "hotel", "school", "other"] = "other"
    indoor: bool | None = None
    website: str | None = Field(default=None, max_length=500)
    accessibility: AccessibilityProfile = Field(default_factory=AccessibilityProfile)
    safety: SafetyProfile = Field(default_factory=SafetyProfile)

    @field_validator("name", "address", "city", "country")
    @classmethod
    def reject_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("value must not be blank")
        return value.strip()

    @field_validator("website")
    @classmethod
    def validate_website(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("https://", "http://")):
            raise ValueError("website must use http:// or https://")
        return value


class VerificationUpdate(StrictModel):
    status: Literal["pending", "verified", "rejected"]
    source: str = Field(min_length=3, max_length=500)
    notes: str | None = Field(default=None, max_length=1000)

    @field_validator("source")
    @classmethod
    def reject_blank_source(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("verification source must not be blank")
        return value.strip()


class SessionCreate(StrictModel):
    starts_at: datetime
    ends_at: datetime
    capacity: int = Field(ge=1, le=10000)
    label: str = Field(default="General admission", min_length=2, max_length=120)

    @model_validator(mode="after")
    def validate_interval(self) -> "SessionCreate":
        if self.starts_at.tzinfo is None or self.ends_at.tzinfo is None:
            raise ValueError("session timestamps must include a timezone")
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be later than starts_at")
        return self


class ReservationCreate(StrictModel):
    seats: int = Field(default=1, ge=1, le=12)
