# Database Architecture — Smart CCTV AI

## Overview

Smart CCTV AI uses **PostgreSQL** as its system of record, accessed through a
**SQLAlchemy 2.0** ORM with the **psycopg 3** driver. Schema changes are managed
exclusively by **Alembic** migrations — `Base.metadata.create_all()` is not used
for schema management.

```
FastAPI (app/main.py)
   │  Depends(get_db)
   ▼
SessionLocal ──► Engine (psycopg 3, connection pool, pool_pre_ping)
   │
   ▼
PostgreSQL  smart_cctv_db  (schema: public)
```

## Configuration

`app/core/config.py` exposes a cached `get_settings()` (pydantic-settings) that
reads `.env`:

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy URL, e.g. `postgresql+psycopg://user:pass@localhost:5432/smart_cctv_db` | required |
| `DB_POOL_SIZE` | Persistent pool connections | 5 |
| `DB_MAX_OVERFLOW` | Extra connections beyond pool size | 10 |
| `DB_POOL_TIMEOUT` | Seconds to wait for a pooled connection | 30 |
| `DB_POOL_RECYCLE` | Recycle connections after N seconds | 1800 |
| `DB_ECHO` | Log all SQL statements | false |

Notes:

- The dialect **must** be `postgresql+psycopg://` (psycopg 3). A bare
  `postgresql://` makes SQLAlchemy look for psycopg2, which is not installed.
- Special characters in the password must be URL-encoded (e.g. `@` → `%40`).
- Never put `?schema=...` or other libpq-unsupported query params in the URL —
  psycopg rejects them with `invalid connection option`.
- `pool_pre_ping=True` validates connections before use; `pool_recycle`
  guards against stale connections.

## ORM layout

```
app/
├── core/config.py          # pydantic-settings
├── db/
│   ├── base.py             # DeclarativeBase (Base.metadata)
│   └── session.py          # engine, SessionLocal, get_db(), check_database_health()
├── models/                 # one module per domain + mixins.py
├── schemas/                # (Pydantic API schemas — future)
├── api/                    # (routers — future)
├── services/               # (business logic — future)
└── main.py                 # FastAPI app, /health, /health/database
alembic/
├── env.py                  # target_metadata = Base.metadata, imports app.models
└── versions/               # migrations
```

Shared column mixins (`app/models/mixins.py`):

- `UUIDPrimaryKeyMixin` — UUID v4 primary key (`uuid` PG type).
- `TimestampMixin` — `created_at` / `updated_at`, `DateTime(timezone=True)`,
  `server_default=now()`, `onupdate=now()`.

## Tables

| Table | Purpose | Key constraints |
|---|---|---|
| `users` | Accounts | unique `email`, hashed passwords only |
| `sites` | Locations (pond, farm, warehouse…) | `created_by → users.id`, `site_type` CHECK |
| `site_memberships` | User↔site access with role | unique-ish per (site,user) via service layer; role CHECK `OWNER/ADMIN/OPERATOR/VIEWER` |
| `edge_devices` | On-site compute nodes | unique `device_identifier`, status CHECK |
| `cameras` | USB/RTSP/IP cameras | FK→sites, FK→edge_devices (nullable, SET NULL) |
| `zones` | Restricted zones per camera | `coordinates` JSONB — same shape as `configs/zones.json` |
| `security_incidents` | One intrusion event | FKs→sites/cameras/zones; type/severity/status CHECKs |
| `security_detections` | Per-track detection records | FK→incidents CASCADE; `bounding_box` JSONB |
| `event_evidence` | Snapshot/clip metadata | FK→incidents CASCADE; stores `storage_key` only |
| `notifications` | Notification attempts | FK→incidents CASCADE; type/status CHECKs |
| `monitoring_controls` | Current pause/resume state per scope (site/camera/zone) | FKs→sites/cameras/zones/users |
| `monitoring_control_logs` | Append-only audit trail | FK→monitoring_controls CASCADE |
| `monitoring_commands` | Commands queued for edge devices | status `PENDING→DELIVERED→APPLIED/FAILED/EXPIRED`; `acknowledged_at` set only on device ACK |

### Design notes

- **Monitoring pause**: `monitoring_controls` stores the *desired* state.
  Recording and device-health monitoring continue; only intrusion alerting is
  paused. Scopes are hierarchical — a site-wide row (camera_id & zone_id NULL)
  plus optional per-camera/per-zone overrides.
- **Offline edge devices**: `monitoring_commands` rows stay `PENDING` until the
  device fetches and acknowledges them (`acknowledged_at`). Nothing is reported
  as applied before ACK.
- **Zones JSONB**: `coordinates` stores `{"points": [{"x": 0-100, "y": 0-100}],
  "frame_width": ..., "frame_height": ...}` — identical to `configs/zones.json`,
  so the existing zone drawing tool's output can be imported directly.
- **Evidence**: binaries live under `storage/snapshots` / `storage/clips`;
  PostgreSQL stores only `storage_key`, size and timestamps.
- **Passwords**: `users.hashed_password` — never plaintext (hashing is the
  auth layer's job, not yet implemented).
- **stream_url**: may embed RTSP credentials; intentionally excluded from API
  schemas. Encrypt before production.

## Entity relationships (Mermaid ER)

```mermaid
erDiagram
    users ||--o{ sites : "created_by"
    users ||--o{ site_memberships : "user_id"
    users ||--o{ site_memberships : "granted_by"
    sites ||--o{ site_memberships : ""
    sites ||--o{ edge_devices : ""
    sites ||--o{ cameras : ""
    sites ||--o{ security_incidents : ""
    edge_devices ||--o{ cameras : ""
    cameras ||--o{ zones : ""
    cameras ||--o{ security_incidents : ""
    zones ||--o{ security_incidents : ""
    security_incidents ||--o{ security_detections : ""
    security_incidents ||--o{ event_evidence : ""
    security_incidents ||--o{ notifications : ""
    monitoring_controls ||--o{ monitoring_control_logs : ""
    monitoring_controls ||--o{ monitoring_commands : ""
    edge_devices ||--o{ monitoring_commands : ""
    users ||--o{ monitoring_controls : "paused_by"
    users ||--o{ monitoring_commands : "issued_by"
    users ||--o{ monitoring_control_logs : "actor"
```

## Alembic workflow

```powershell
# Apply migrations
.venv\Scripts\alembic upgrade head

# Create a new migration after model changes
.venv\Scripts\alembic revision --autogenerate -m "describe change"

# ALWAYS review the generated file before upgrading

# Verify no drift between models and DB
.venv\Scripts\alembic check

# Roll back one revision
.venv\Scripts\alembic downgrade -1
```

`alembic/env.py` reads `DATABASE_URL` from `app.core.config.get_settings()` —
the same source the app uses — and sets `target_metadata = Base.metadata`
after importing `app.models` (which registers every table).

> Note: a pre-existing **empty stub** `users` table (integer id, `name`,
> `email`) was found in `smart_cctv_db` and was dropped by the initial
> migration (`de35752bc329`) before creating the real `users` table.

## Running the application

```powershell
.venv\Scripts\uvicorn app.main:app --reload
```

Endpoints:

- `GET /health` — liveness.
- `GET /health/database` — executes `SELECT 1` through the app's session and
  reports real connectivity.

## Running tests

```powershell
.venv\Scripts\python -m pytest tests/ -v
```

`tests/test_db.py` covers: real DB connectivity, model metadata registration,
FK presence in the live schema, an ORM insert/cleanup round-trip, and both
health endpoints via FastAPI's TestClient.

## Indexes

FK columns and high-cardinality query columns are indexed
(`ix_*`): `users.email` (unique), `edge_devices.device_identifier` (unique),
`site_memberships.site_id/user_id`, `cameras.site_id/edge_device_id`,
`zones.camera_id`, `security_incidents.site_id/camera_id/zone_id/status`,
`security_detections.incident_id/track_id/detected_at`,
`event_evidence.incident_id`, `notifications.incident_id/status`,
`monitoring_*` scope and status columns.
