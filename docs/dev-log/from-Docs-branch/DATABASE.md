# AeroSync AI Database Design

## Current Database

SQLite:

aerosync.db

---

# Activities Table

Stores workout information.

Fields:

| Field | Description |
|-|-|
| id | Activity identifier |
| sport_type | Activity type |
| distance | Distance |
| moving_time | Duration |
| elevation | Elevation gain |
| average_watts | Average power |
| heart_rate | Heart rate |

---

# Future Tables

## Athlete Profile

Stores:

- FTP
- Weight
- Training zones

---

## Heart Rate Streams

Stores:

- Second-by-second heart rate

---

## Power Streams

Stores:

- Second-by-second power data

---

# Database Philosophy

Store raw data first.

Calculate insights separately.
