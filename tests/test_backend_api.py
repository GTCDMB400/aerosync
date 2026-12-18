import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_auth_and_profile_flow():
    login_res = client.post("/api/auth/login", data={"username": "athlete@example.test", "password": "test-password-placeholder"})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    
    headers = {"Authorization": f"Bearer {token}"}
    
    prof_res = client.get("/api/auth/profile", headers=headers)
    assert prof_res.status_code == 200
    assert "display_name" in prof_res.json()
    assert "created_at" in prof_res.json()

def test_analytics_and_activity_filtering():
    login_res = client.post("/api/auth/login", data={"username": "athlete@example.test", "password": "test-password-placeholder"})
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}
    
    summary_res = client.get("/api/analytics/summary", headers=headers)
    assert summary_res.status_code == 200
    assert "activity_count" in summary_res.json()
    
    act_res = client.get("/api/activities/?sport=Ride&limit=5", headers=headers)
    assert act_res.status_code == 200
    assert isinstance(act_res.json(), list)

def test_strava_status():
    login_res = client.post("/api/auth/login", data={"username": "athlete@example.test", "password": "test-password-placeholder"})
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}
    
    res = client.get("/api/strava/status", headers=headers)
    assert res.status_code == 200
    assert "connected" in res.json()
