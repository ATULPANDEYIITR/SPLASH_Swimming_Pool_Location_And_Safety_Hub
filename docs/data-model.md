# Data Model

## pools

| Column | Meaning |
|---|---|
| id | Generated stable identifier |
| name, address, city, region, country | Facility identity and location description |
| latitude, longitude | WGS84 coordinates, bounded by schema and database |
| facility_type, indoor, website | Facility attributes |
| accessibility_json | Nullable operator-reported access features |
| safety_json | Nullable operator-published safety facts |
| verification_status | unverified, pending, verified, or rejected |
| verification_source, verification_notes | Evidence/source reference and context |
| verified_at | UTC-aware verification event timestamp |
| created_at, updated_at | UTC timestamps |

The source reference is provenance, not independent validation by the application.

## pool_sessions

A session belongs to one pool, has a timezone-aware interval, a positive capacity, a non-negative reserved seat count, and an open/cancelled/closed status. A database check enforces `reserved_seats <= capacity`.

## reservations

A reservation refers to a session, stores 1–12 seats, and uses active/cancelled state. It does not store a swimmer name, child profile, health data, or payment instrument.

## audit_events

Append-only events include event type, resource type and ID, actor label, JSON metadata, and UTC timestamp. The current shared-key authentication maps writes to a generic `api-key` actor; it does not identify a human operator.

## Unknown values

Nullable access and safety facts represent unknown or unreported information. Clients should display “not reported” rather than implying a facility lacks or has a feature.
