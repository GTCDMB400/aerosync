# AeroSync AI — Day 2 Engineering Log

**System Version:** `v0.2.0-alpha`  
**Development Environment:** Vultr VPS / Ubuntu / Python 3 virtual environment  
**Project Directory:** `/opt/aerosync`  
**Day:** 2

---

# 1. Day 2 Overview

Day 2 focused on turning the AeroSync AI prototype into a more reliable and controlled data-analysis system.

The primary improvement was replacing unrestricted AI-generated SQL with a **deterministic tool-calling architecture**.

Instead of allowing Gemini to directly generate arbitrary SQL queries, Gemini now selects predefined Python functions that perform verified database operations.

This creates a safer architecture:

```text
User Question
      |
      v
    Gemini
      |
      v
Tool Selection
      |
      v
Verified Python Function
      |
      v
    SQLite
      |
      v
Verified Result
      |
      v
    Gemini
      |
      v
Natural Language Answer
```
## 1. Current Architecture

The system operates as a **CLI-driven, single-dispatch tool execution loop**.

```
┌─────────────────────────────────────────────────────────────┐
│                   CLI Entry Point (agent.py)                │
└──────────────────────────────┬──────────────────────────────┘
                               │ Prompt + Tool Metadata
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             Gemini API (gemini-flash-latest)                │
└──────────────────────────────┬──────────────────────────────┘
                               │ Single Function Call Payload
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Tool Dispatcher (ai_tools.py)               │
└──────────────────────────────┬──────────────────────────────┘
                               │ Parameterized SQL
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                   SQLite DB (aerosync.db)                   │
└──────────────────────────────┬──────────────────────────────┘
                               │ Text Result
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             Gemini API (Context Synthesis Pass)             │
└──────────────────────────────┬──────────────────────────────┘
                               │ Final Answer
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                        Terminal Output                      │
└─────────────────────────────────────────────────────────────┘

```

---

## 2. Current Files and Purposes

| File | Purpose |
| --- | --- |
| `.env` | Local secret storage (`STRAVA_*`, `GEMINI_API_KEY`). Loaded at runtime via `python-dotenv`. |
| `.gitignore` | Excludes secrets, database files (`*.db`), virtual environments (`venv/`), and tokens from Git. |
| `database.py` | Database schema initialization script for `/opt/aerosync/aerosync.db`. |
| `aerosync.db` | SQLite database storing activity telemetry, streams, and metrics tables. |
| `data_check.py` | Health inspection script outputting activity counts, date ranges, missing metric percentages, and sport breakdowns. |
| `ai_tools.py` | Contains 4 deterministic database query functions (`get_total_volume`, `get_average_power`, `get_best_activity`, `get_sport_breakdown`) registered for Gemini function calling. |
| `agent.py` | CLI agent wrapper that initializes `genai.Client`, invokes Gemini with tool definitions, dispatches tool execution, and synthesizes final natural language output. |
| `tests/test_questions.md` | Functional regression testing matrix tracking queries, target tools, and verification status. |

---

## 3. What Is Actually Implemented

* **Relational Telemetry Vault:** SQLite setup with populated `activities` table tracking distance, duration, elevation, speed, watts, heart rate, calories, and suffer score across 52 logged sessions.
* **Deterministic Function Calling:** Gemini function-calling pipeline that routes user queries directly to standard Python functions instead of asking the LLM to generate SQL.
* **Basic Multi-Sport Telemetry:** Distinct query isolation for `Ride`, `VirtualRide`, `Swim`, `Run`, and `Walk`.
* **Basic Edge Case Safeguards:** SQL filters (`WHERE average_watts IS NOT NULL`) preventing `NoneType` errors and zero-division during aggregation.

---

## 4. What Is Still Only Planned

* **Always-On Web Service:** No persistent HTTP server or FastAPI background service currently exists.
* **Automated Data Ingestion:** No Strava Webhook listener or real-time sync pipeline exists; ingestion currently requires manual script runs.
* **Date-Aware AI Queries:** Tools cannot accept temporal parameters (e.g., "last week", "this month", "July 2026").
* **Multi-Tool Iteration Loop:** `agent.py` cannot chain multiple tools or handle multi-turn conversations.
* **Stream Calculations:** The `activity_streams` and `activity_metrics` tables are defined in schema but unpopulated (no Normalized Power, Intensity Factor, or Training Stress Score calculations).
* **Frontend Application:** No Next.js user interface or API backend exists.

---

## 5. Technical Weaknesses

1. **Temporal Blindness (High Impact):** Asking "How far did I swim this week?" routes to `get_total_volume(sport_type='Swim')` and returns **all-time** distance because tools lack start/end date parameters.
2. **Single-Tool Execution Cap:** `agent.py` evaluates only `response.function_calls[0]`. Complex prompts requiring two queries (e.g., "Compare my cycling volume in July vs August") fail.
3. **No Web Entrypoint:** The system relies strictly on `python3 agent.py "prompt"`, preventing external apps, webhooks, or frontends from interacting with it.
4. **Fragile Tool Execution:** `ai_tools.py` lacks internal `try/except` blocks. A malformed input or database lock immediately crashes the CLI agent.
5. **Static Sync Model:** Workout data becomes instantly stale unless a developer manually executes sync scripts.

---

## 6. Recommended Day 3 Objective

### Milestone: Always-On FastAPI Webhook Engine & Date-Aware AI Query Layer

To transition AeroSync AI from a CLI prototype into a real application foundation, Day 3 will focus on **building the HTTP core and fixing the AI's temporal limitations**.

#### Core Objectives

1. **FastAPI Web Service:** Deploy a persistent web server with health checks, API routing, and an automated Strava Webhook verification/ingestion endpoint.
2. **Date-Aware Tool Suite:** Refactor `ai_tools.py` and `agent.py` so the AI can resolve queries scoped by relative or absolute date ranges ("last 7 days", "this month", "between June and August").

---

## 7. Step-by-Step Implementation Plan

### Phase 1: Date-Aware Tool Architecture (`ai_tools.py`)

* Add optional `start_date` and `end_date` (ISO format `YYYY-MM-DD`) parameters to `get_total_volume`, `get_average_power`, and `get_best_activity`.
* Update tool docstrings to explicitly instruct Gemini on how to parse relative dates relative to current time.
* Add robust `try/except` handling inside database tools.

### Phase 2: Agent Refactoring & Multi-Call Engine (`agent.py`)

* Refactor agent logic into a reusable `run_agent_query(user_prompt: str)` function.
* Add systemic support for handling sequential/multiple tool call payloads.
* Integrate dynamic system instructions providing current date awareness to the model.

### Phase 3: FastAPI Core Server Setup (`main.py`, `config.py`)

* Install `fastapi` and `uvicorn`.
* Implement core FastAPI app structure with health routes (`GET /health`) and configuration management.
* Expose an AI Query HTTP POST endpoint (`POST /api/v1/query`) wrapping `run_agent_query`.

### Phase 4: Automated Strava Webhook Integration (`routers/webhook.py`)

* Implement Strava Webhook Handshake endpoint (`GET /api/v1/strava/webhook`) handling `hub.challenge` verification.
* Implement Strava Webhook Event endpoint (`POST /api/v1/strava/webhook`) to handle real-time `activity.create` push events.
* Implement background task processing (`BackgroundTasks`) to fetch full activity JSON from Strava and upsert into `/opt/aerosync/aerosync.db`.

### Phase 5: Verification & End-to-End Testing

* Execute date-filtered query tests (e.g., queries scoped to specific weeks or months).
* Test the local FastAPI endpoint via `curl` and verify automated webhook payload ingestion.

---

## 8. Day 3 Success Criteria

1. **Active HTTP Service:** FastAPI server running via `uvicorn` on the Vultr instance responding to `GET /health`.
2. **Strava Webhook Compliance:** Successful verification response (`hub.challenge`) on `GET /api/v1/strava/webhook`.
3. **Automated Event Ingestion:** A simulated `POST` activity creation event triggers a background fetch and writes the new activity directly into `aerosync.db`.
4. **Temporal Intelligence Verification:** The query `"How many kilometers did I ride in July 2026?"` successfully executes a date-bounded SQL query rather than returning all-time volume.

---

*Standing by for your confirmation to begin Phase 1.*
