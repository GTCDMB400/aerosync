# AeroSync AI — Database Architecture & Schema Specification

## Overview
- **Database Engine:** SQLite 3
- **Primary Database File:** `aerosync.db` (override with `AEROSYNC_DB_PATH`)
- **Data Source:** Primary ingestion via Strava REST API v3.
- **Unit Conventions:** Distance in meters, duration in seconds, speed in meters/second, power in watts, elevation in meters.

---

## Schema Reference

### 1. `activities` Table
Stores aggregated, activity-level telemetry and metadata for every synced session.

| Column Name | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY` | Unique Strava Activity ID |
| `name` | `TEXT` | `NOT NULL` | User-defined title of the activity |
| `sport_type` | `TEXT` | `NOT NULL` | Normalized sport category (`Ride`, `VirtualRide`, `Swim`, `Run`, `Walk`) |
| `distance_meters` | `REAL` | `DEFAULT 0.0` | Total workout distance in meters |
| `moving_time_seconds` | `INTEGER` | `DEFAULT 0` | Active moving time in seconds |
| `total_elevation_gain` | `REAL` | `DEFAULT 0.0` | Total vertical climbing gained in meters |
| `start_date` | `TEXT` | `NOT NULL` | ISO 8601 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`) |
| `average_speed` | `REAL` | `NULLABLE` | Average speed in meters per second |
| `average_watts` | `REAL` | `NULLABLE` | Average power output in watts |
| `max_watts` | `REAL` | `NULLABLE` | Peak power output recorded during activity |
| `average_heartrate` | `REAL` | `NULLABLE` | Mean heart rate in beats per minute (BPM) |
| `max_heartrate` | `REAL` | `NULLABLE` | Peak heart rate in BPM |
| `calories` | `REAL` | `NULLABLE` | Estimated energy expenditure in kilocalories |
| `suffer_score` | `REAL` | `NULLABLE` | Strava relative effort score |
| `user_id` | `INTEGER` | `OPTIONAL` | Athlete owner when multi-row ownership exists. **Omitted** on classic single-athlete DBs. The read-only agent scopes by `AEROSYNC_OWNER_USER_ID` or the sole distinct `user_id` when the column is present; without it, the whole table is treated as the single athlete. |

---

### 2. `activity_streams` Table
Stores second-by-second high-frequency telemetry.

| Column Name | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `activity_id` | `INTEGER` | `FOREIGN KEY` | References `activities(id)` |
| `time_seconds` | `INTEGER` | `NOT NULL` | Elapsed time offset from workout start |
| `watts` | `REAL` | `NULLABLE` | Instantaneous power in watts |
| `heartrate` | `INTEGER` | `NULLABLE` | Instantaneous heart rate in BPM |
| `cadence` | `INTEGER` | `NULLABLE` | Instantaneous cycling/running cadence (RPM/SPM) |

---

### 3. `activity_metrics` Table
Stores pre-calculated derived physiological stress and intensity metrics.

| Column Name | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `activity_id` | `INTEGER` | `PRIMARY KEY, FOREIGN KEY` | References `activities(id)` |
| `normalized_power` | `REAL` | `NULLABLE` | 30-second rolling average exponentially weighted power |
| `intensity_factor` | `REAL` | `NULLABLE` | Ratio of Normalized Power to Functional Threshold Power (FTP) |
| `training_stress_score` | `REAL` | `NULLABLE` | Quantified workload stress units based on NP and IF |

---

## Data Integrity Rules
1. **Power Filtering:** Indoor (`VirtualRide`) and outdoor (`Ride`) cycling activities with missing power meters store `average_watts` as `NULL`. Aggregations MUST explicitly filter `WHERE average_watts IS NOT NULL`.
2. **Sport Type Isolation:** `Ride` and `VirtualRide` must be distinct in database queries to avoid conflating outdoor terrain workouts with indoor virtual rides.
