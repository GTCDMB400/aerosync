# AeroSync AI Database Design

## Database Strategy

### MVP

AeroSync currently uses SQLite because the MVP is a single-user prototype and does not require a database server.

Database file on the development VPS:

```text
/opt/aerosync/aerosync.db
```

The database should **never be committed to the public repository** because it contains personal fitness data.

### Future Production

PostgreSQL is the planned production database once AeroSync becomes multi-user and concurrent writes justify the additional infrastructure.

---

# Current `activities` Table

The current activity table stores normalized summary information imported from Strava.

| Field | Type | Purpose |
| --- | --- | --- |
| `id` | INTEGER | External activity identifier / primary key |
| `name` | TEXT | Activity name |
| `sport_type` | TEXT | Activity category such as Ride, VirtualRide, Run, Swim, or Walk |
| `distance_meters` | REAL | Recorded distance |
| `moving_time_seconds` | INTEGER | Moving duration |
| `total_elevation_gain` | REAL | Elevation gain |
| `start_date` | TEXT | Activity start timestamp |
| `average_speed` | REAL | Average recorded speed |
| `average_watts` | REAL | Average power when available |
| `max_watts` | REAL | Maximum power when available |
| `average_heartrate` | REAL | Average heart rate when available |
| `max_heartrate` | REAL | Maximum heart rate when available |
| `calories` | REAL | Calories when supplied by the source |
| `suffer_score` | REAL | Strava suffer score when supplied |

Missing values are expected. Not every sport or source device provides power, heart rate, calories, or other metrics.

---

# Planned / Partially Implemented Telemetry Tables

## `activity_streams`

Intended to store second-by-second or sample-by-sample activity streams.

Current planned fields:

- `activity_id`
- `time_seconds`
- `watts`
- `heartrate`
- `cadence`

The schema exists in the MVP design, but the current ingestion pipeline does not yet populate complete stream data.

## `activity_metrics`

Intended to store derived performance metrics such as:

- Normalized Power
- Intensity Factor
- Training Stress Score

These metrics should only be stored after their calculation methodology is explicitly defined and tested. They are not currently treated as authoritative data.

---

# Data Philosophy

## Store Raw Data First

Source data should be preserved as faithfully as practical before deriving additional metrics.

## Separate Source Data From Calculations

Imported values and calculated values should not be mixed together without clear provenance.

## Handle Missing Data Explicitly

A missing heart-rate value is different from a heart rate of zero. Query tools should account for missing metrics instead of silently treating them as valid measurements.

## Protect Personal Data

The database can contain sensitive information about an athlete's activities and routines. Local development databases, OAuth tokens, and personal exports must stay outside the public repository.
