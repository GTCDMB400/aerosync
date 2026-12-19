# AeroSync AI Architecture

## Current MVP Architecture

The current MVP is a CLI-driven, single-user system running on a Vultr Ubuntu VPS.

```text
                    User Question
                         |
                         v
                    agent.py
                         |
                         v
                 Gemini Flash Latest
                         |
                    Tool Selection
                         |
                         v
                  ai_tools.py
                         |
                  Parameterized SQL
                         |
                         v
                    SQLite DB
                  aerosync.db
                         |
                         v
                  Verified Result
                         |
                         v
                  Gemini Synthesis
                         |
                         v
                 Terminal Response
```

### Key architectural rule

Gemini should not have unrestricted access to the database in the MVP.

Instead, the model selects predefined Python functions. Those functions perform controlled database operations and return verified results for the model to explain.

This separation is intended to reduce hallucinated calculations and make database access easier to test.

---

# Current Components

| Component | Responsibility |
| --- | --- |
| `agent.py` | Receives the natural-language question, invokes Gemini, dispatches tool calls, and synthesizes the result. |
| `ai_tools.py` | Provides controlled database functions for common fitness queries. |
| `database.py` | Initializes the SQLite schema. |
| `data_check.py` | Audits data coverage and missing metrics. |
| `ingest.py` | Imports historical Strava activities. |
| SQLite | Stores normalized activity data and planned telemetry tables. |
| Strava API | Current external fitness-data source. |
| Gemini API | Current reasoning and natural-language layer. |

---

# Current Limitations

The architecture is intentionally small, but it currently has important limitations:

- Queries are primarily single-tool operations.
- Tools do not yet provide complete date-range semantics.
- There is no persistent HTTP API.
- There is no automated webhook ingestion.
- There are no user accounts or multi-user isolation controls.
- Stream and derived-metric tables are not yet populated by the current ingestion pipeline.

These limitations are tracked in the Day 2 engineering log and roadmap.

---

# Planned Production Architecture

When demand justifies it, the system can evolve toward:

```text
Users
  |
  v
Web Frontend
  |
  v
FastAPI Backend
  |
  +--------------------+
  |                    |
  v                    v
AI Agent           Background Jobs
  |                    |
  v                    v
Analytics Tools    Fitness APIs
  |                    |
  +---------+----------+
            |
            v
       PostgreSQL
            |
            v
     Object/Stream Storage
```

Potential production components include PostgreSQL, Redis/background workers, Docker, Nginx, and a web frontend. They should be introduced only when required by real usage.

---

# Design Principles

## Accuracy First

AI should explain calculations performed by deterministic application code wherever possible.

## Data Ownership

AeroSync should treat an athlete's fitness data as user-owned and sensitive.

## Modular Integrations

Fitness-platform connectors should be isolated so one API can be added, changed, or removed without rewriting the entire system.

## Replaceable Intelligence Layer

The initial AI provider is Gemini. Future versions may support other hosted models or local models without coupling the database layer to a specific provider.

## Validate Before Scaling

Architecture should follow actual usage. A larger database, background queue, or multi-server deployment is justified by measured requirements rather than assumptions.
