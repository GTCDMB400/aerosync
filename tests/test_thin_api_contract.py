"""Fixture/smoke tests for the thin root API contract (main.py).

No live Vultr inference or Strava. Agent is stubbed; profile uses a temp SQLite file.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Auth + DB must be set before importing main (thin_auth loads dotenv at import).
os.environ["JWT_SECRET"] = "test-jwt-secret-not-for-production"
os.environ["AEROSYNC_ATHLETE_PASSWORD"] = "test-athlete-password"
os.environ["AEROSYNC_ENV"] = "test"
os.environ.pop("ENV", None)


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "contract.db"
    monkeypatch.setenv("AEROSYNC_DB_PATH", str(db_path))
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-not-for-production")
    monkeypatch.setenv("AEROSYNC_ATHLETE_PASSWORD", "test-athlete-password")

    import main as main_mod

    monkeypatch.setattr(
        main_mod,
        "run_agent_query",
        lambda q: f"STUB:{q}",
    )

    with TestClient(main_mod.app) as test_client:
        yield test_client


def _login(client: TestClient) -> dict[str, str]:
    res = client.post("/auth/login", json={"password": "test-athlete-password"})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_public(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "online"}


def test_protected_routes_require_auth(client: TestClient):
    assert client.get("/athlete/profile").status_code == 401
    assert client.get("/athlete/digest").status_code == 401
    assert client.post("/query", json={"query": "hi"}).status_code == 401
    assert client.post(
        "/athlete/profile",
        json={
            "name": "X",
            "ftp": 200,
            "weight_kg": 70,
            "height_cm": 175,
            "preferred_sports": "cycling",
        },
    ).status_code == 401


def test_login_rejects_bad_password(client: TestClient):
    res = client.post("/auth/login", json={"password": "wrong"})
    assert res.status_code == 401


def test_profile_roundtrip(client: TestClient):
    headers = _login(client)
    payload = {
        "name": "Fixture Athlete",
        "ftp": 255.0,
        "weight_kg": 72.5,
        "height_cm": 180.0,
        "preferred_sports": "cycling, swimming",
    }
    put = client.post("/athlete/profile", json=payload, headers=headers)
    assert put.status_code == 200
    body = put.json()
    assert body["status"] == "success"
    assert body["profile"] == payload

    got = client.get("/athlete/profile", headers=headers)
    assert got.status_code == 200
    assert got.json() == payload


def test_digest_uses_stubbed_agent(client: TestClient):
    headers = _login(client)
    res = client.get("/athlete/digest?days=7", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["timeframe_days"] == 7
    assert data["digest"].startswith("STUB:")
    assert "raw_stats" in data
    assert "sport_breakdown" in data["raw_stats"]


def test_query_contract(client: TestClient):
    headers = _login(client)
    res = client.post("/query", json={"query": "swim volume"}, headers=headers)
    assert res.status_code == 200
    assert res.json() == {
        "query": "swim volume",
        "response": "STUB:swim volume",
    }


def test_query_rejects_blank(client: TestClient):
    headers = _login(client)
    res = client.post("/query", json={"query": "   "}, headers=headers)
    assert res.status_code == 422


def test_unicode_password_login(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setenv("AEROSYNC_ATHLETE_PASSWORD", "pässwörd-测试")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-not-for-production")
    monkeypatch.setenv("AEROSYNC_DB_PATH", str(tmp_path / "u.db"))
    import main as main_mod

    monkeypatch.setattr(main_mod, "run_agent_query", lambda q: f"STUB:{q}")
    with TestClient(main_mod.app) as c:
        ok = c.post("/auth/login", json={"password": "pässwörd-测试"})
        assert ok.status_code == 200, ok.text
        bad = c.post("/auth/login", json={"password": "pässwörd-错"})
        assert bad.status_code == 401


def test_cors_origins_drop_wildcard(monkeypatch: pytest.MonkeyPatch):
    import main as main_mod

    monkeypatch.setenv("CORS_ORIGINS", "*,http://localhost:5173")
    origins = main_mod._cors_origins()
    assert "*" not in origins
    assert "http://localhost:5173" in origins

    monkeypatch.setenv("CORS_ORIGINS", "*")
    fallback = main_mod._cors_origins()
    assert "*" not in fallback
    assert fallback  # never empty
