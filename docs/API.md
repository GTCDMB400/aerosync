# AeroSync thin HTTP API contract

**Canonical entrypoint:** repo-root `main.py` (`uvicorn main:app`).

This is the single request/response contract for the thin browser UI and for
clients that share the CLI agent path (`agent.run_agent_query`). Do **not**
treat `backend/` routers (`/api/auth`, `/api/analytics`, …) as the thin-browser
contract unless a later track deliberately retires root `main.py`.

**Auth model:** single-athlete Bearer JWT. Multi-user / coach / team are out of
scope.

**Secrets:** never send `VULTR_INFERENCE_API_KEY`, Strava tokens, or DB paths to
the client. The LLM runs only on the server via the agent (Vultr Serverless
Inference, OpenAI-compatible chat completions).

---

## Environment (server)

| Variable | Role |
| --- | --- |
| `AEROSYNC_ATHLETE_PASSWORD` | Required for `POST /auth/login` |
| `JWT_SECRET` | **Required** when `AEROSYNC_ENV` or `ENV` is `production` / `prod`; non-prod may use gitignored `.jwt_secret_local` |
| `CORS_ORIGINS` | Comma-separated allow-list (default: Vite localhost origins). Never `*` with credentials |
| `AEROSYNC_DB_PATH` | SQLite path for athlete profile (default `aerosync.db`) |
| `VULTR_INFERENCE_API_KEY` | Server-only; Vultr Serverless Inference bearer key |
| `AEROSYNC_LLM_MODEL` / `VULTR_INFERENCE_MODEL` | Optional model id (default `deepseek-v4.1-flash-1214`) |
| `GEMINI_API_KEY` / `GOOGLE_API_KEY` | Legacy optional; **not** used by the agent path |

---

## Endpoints

### `GET /health` — public

No auth.

```json
{ "status": "online" }
```

### `POST /auth/login` — public

Request:

```json
{ "password": "<AEROSYNC_ATHLETE_PASSWORD>" }
```

Response `200`:

```json
{ "access_token": "<jwt>", "token_type": "bearer" }
```

Errors: `401` invalid password; `503` password (or production JWT secret) not configured.

### `GET /athlete/profile` — Bearer required

Response `200`:

```json
{
  "name": "Athlete",
  "ftp": 200.0,
  "weight_kg": 70.0,
  "height_cm": 175.0,
  "preferred_sports": "cycling, swimming"
}
```

### `POST /athlete/profile` — Bearer required

Request body = full profile object (same shape as GET).

Response `200`:

```json
{
  "status": "success",
  "profile": {
    "name": "Athlete",
    "ftp": 255.0,
    "weight_kg": 70.0,
    "height_cm": 175.0,
    "preferred_sports": "cycling, swimming"
  }
}
```

### `GET /athlete/digest?days=30` — Bearer required

`days` optional (default `30`, allowed `1..365`).

Response `200`:

```json
{
  "timeframe_days": 30,
  "digest": "<agent natural-language summary string>",
  "raw_stats": {
    "timeframe_days": 30,
    "total_activities": 18,
    "total_distance_km": 345.2,
    "total_moving_time_hours": 14.5,
    "sport_breakdown": {
      "cycling": {
        "count": 12,
        "distance_km": 320.5,
        "moving_time_hours": 11.2,
        "avg_watts": 195,
        "peak_watts": 450
      },
      "swimming": {
        "count": 6,
        "distance_km": 24.7,
        "moving_time_hours": 3.3
      }
    }
  }
}
```

> Note: `raw_stats` may still be placeholder/fixture-shaped until a later track
> wires real aggregates from SQLite. `digest` always comes from
> `run_agent_query`.

### `POST /query` — Bearer required

Request:

```json
{ "query": "What was my swim volume last 30 days?" }
```

Response `200`:

```json
{
  "query": "What was my swim volume last 30 days?",
  "response": "<agent reply string>"
}
```

Empty / whitespace-only `query` → `422`.

---

## Frontend alignment

Active UI entry: `frontend/src/main.tsx` → `App.tsx` → `frontend/src/services/api.ts`.

| UI action | API |
| --- | --- |
| Sign-in | `POST /auth/login` |
| Dashboard profile / FTP | `GET /athlete/profile` |
| Training digest | `GET /athlete/digest?days=` |
| Settings save | `POST /athlete/profile` |
| AI Coach chat | `POST /query` `{ "query" }` → read `.response` |

Set `VITE_API_URL` or use the Vite proxy (same-origin `/health`, `/auth`, `/athlete`, `/query` → `127.0.0.1:8000`).

---

## Deferred (not this contract PR)

- Deep SQL owner-scope / `sqlite_schema` hardening inside the agent tools
- Replacing fixture/placeholder `raw_stats` with live aggregates
- Multi-user, coach, team, registration
- Live Strava OAuth (fixtures first)
- Unifying or retiring dual `backend/` FastAPI surface
- VPS deploy / systemd changes
