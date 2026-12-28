CREATE TABLE IF NOT EXISTS pools (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    region TEXT,
    country TEXT NOT NULL,
    latitude REAL NOT NULL CHECK(latitude BETWEEN -90 AND 90),
    longitude REAL NOT NULL CHECK(longitude BETWEEN -180 AND 180),
    facility_type TEXT NOT NULL,
    indoor INTEGER,
    website TEXT,
    accessibility_json TEXT NOT NULL,
    safety_json TEXT NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'unverified',
    verification_source TEXT,
    verification_notes TEXT,
    verified_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pools_city ON pools(city COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_pools_coordinates ON pools(latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_pools_verification ON pools(verification_status, verified_at);

CREATE TABLE IF NOT EXISTS pool_sessions (
    id TEXT PRIMARY KEY,
    pool_id TEXT NOT NULL REFERENCES pools(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    reserved_seats INTEGER NOT NULL DEFAULT 0 CHECK(reserved_seats >= 0),
    status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open', 'cancelled', 'closed')),
    created_at TEXT NOT NULL,
    CHECK(reserved_seats <= capacity),
    CHECK(ends_at > starts_at)
);
CREATE INDEX IF NOT EXISTS idx_sessions_pool_start ON pool_sessions(pool_id, starts_at);

CREATE TABLE IF NOT EXISTS reservations (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES pool_sessions(id) ON DELETE CASCADE,
    seats INTEGER NOT NULL CHECK(seats BETWEEN 1 AND 12),
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'cancelled')),
    created_at TEXT NOT NULL,
    cancelled_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_reservations_session ON reservations(session_id, status);

CREATE TABLE IF NOT EXISTS audit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    actor TEXT NOT NULL,
    metadata_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_resource ON audit_events(resource_type, resource_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_events(created_at DESC);
