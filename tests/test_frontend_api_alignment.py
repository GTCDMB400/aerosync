"""Ensure frontend thin client paths match root main.py contract."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_TS = ROOT / "frontend" / "src" / "services" / "api.ts"


def test_api_ts_uses_thin_contract_paths():
    text = API_TS.read_text(encoding="utf-8")
    assert "/health" in text
    assert "/auth/login" in text
    assert "/athlete/profile" in text
    assert "/athlete/digest" in text
    assert "/query" in text
    assert "query: message" in text
    # Must not target orphaned backend routers for the thin contract helpers.
    assert "/api/auth/login" not in text
    assert "/api/analytics" not in text
    assert "/api/strava" not in text
    assert "/api/activities" not in text


def test_chat_interface_reads_response_field():
    chat = (ROOT / "frontend" / "src" / "components" / "ChatInterface.tsx").read_text(
        encoding="utf-8"
    )
    assert "res.response" in chat
    assert "res.answer" not in chat


def test_api_ts_401_handles_stale_and_late_tokens():
    text = API_TS.read_text(encoding="utf-8")
    assert "requestTokenStillActive" in text
    assert "storageAlreadyCleared" in text
    assert "aerosync:unauthorized" in text
