# AeroSync

Personal training analytics CLI and thin HTTP API. Ask natural-language questions over a local SQLite activity store via a small, parameterized tool set (Vultr Serverless Inference / DeepSeek) — no arbitrary SQL surface to the model beyond a guarded read-only path.

This repository is a **sanitized** copy of the live `/opt/aerosync` deployment. Secrets, databases, logs, virtualenvs, `node_modules`, build artifacts, and backup trees are **not** included.

## Privacy

- Do not commit `.env`, tokens, or `*.db` files.
- Prefer fixtures for Strava/ingest tests; never commit refresh or access tokens.
- Rotate any credential that previously lived in a systemd unit or was hardcoded on the VPS before wider use.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill VULTR_INFERENCE_API_KEY; optional AEROSYNC_LLM_MODEL / VULTR_INFERENCE_MODEL, AEROSYNC_DB_PATH, Strava names
```

Default model id: `deepseek-v4.1-flash-1214` (closest catalog match to the requested “DeepSeek 1217”, which was not listed on 2026-12-18). Point `AEROSYNC_DB_PATH` at a local SQLite DB you create yourself (schema notes in `DATABASE.md`). No production athlete data ships in this repo.

Backend-only (Day-style FastAPI under `backend/`):

```bash
pip install -r backend/requirements.txt
```

Frontend (optional Vite UI):

```bash
cd frontend && npm install && npm run dev
```

## Run — CLI agent

```bash
python agent.py "What was my total swim volume last 30 days?"
```

Core modules: `agent.py`, `ai_tools.py`, `ingest.py` (needs `STRAVA_ACCESS_TOKEN` in env), `profile_manager.py`, `database.py`.

## Run — thin HTTP API

Live production entrypoint is the **repo-root** `main.py` (not `backend/main.py`):

```bash
# set AEROSYNC_ATHLETE_PASSWORD (and JWT_SECRET in production) in .env
uvicorn main:app --host 127.0.0.1 --port 8000
```

Contract (see [`docs/API.md`](docs/API.md)):

| Method | Path | Auth |
| --- | --- | --- |
| `GET` | `/health` | public |
| `POST` | `/auth/login` | public (password → JWT) |
| `GET`/`POST` | `/athlete/profile` | Bearer |
| `GET` | `/athlete/digest` | Bearer |
| `POST` | `/query` | Bearer → `agent.run_agent_query` |

Frontend Vite proxies those paths to `:8000` when `VITE_API_URL` is empty.

## Tests

```bash
pytest tests/test_thin_api_contract.py tests/test_frontend_api_alignment.py -q
```

Contract smoke tests stub the agent and use a temp SQLite profile DB — no Vultr/Strava secrets. LLM unit tests mock chat completions (no live `VULTR_INFERENCE_API_KEY`). Broader `pytest tests/` still needs a local DB for some agent/backend suites.

## Layout

| Path | Role |
| --- | --- |
| `agent.py` / `ai_tools.py` | CLI MVP agent + tools |
| `main.py` | Thin FastAPI over the agent |
| `backend/` | Secondary FastAPI surface (auth, Strava routers) |
| `frontend/` | Vite/React UI source |
| `tests/` | pytest suite |
| `docs/` | Architecture / deployment notes |
| `.env.example` | Env **names** only |
