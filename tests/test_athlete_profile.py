import uuid
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal, engine, Base
from backend.models import User
from backend.auth import create_access_token

client = TestClient(app)

def test_athlete_profile_isolation_and_persistence():
    # Ensure database tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 1. Create User A directly in DB
    uid_a = str(uuid.uuid4())[:8]
    email_a = f"athlete_{uid_a}@test.local"
    user_a = User(email=email_a, hashed_password="hashed_password_placeholder")
    db.add(user_a)
    db.commit()
    db.refresh(user_a)

    # JWT sub contains user_a.id (integer primary key)
    token_a = create_access_token(data={"sub": str(user_a.id)})
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # 2. GET Profile for User A (Initial state should be nulls)
    get_a = client.get("/api/athlete/profile", headers=headers_a)
    assert get_a.status_code == 200, f"GET profile failed: {get_a.text}"
    assert get_a.json()["ftp"] is None
    assert get_a.json()["weight"] is None

    # 3. PATCH Partial Update for User A
    patch_a = client.patch("/api/athlete/profile", headers=headers_a, json={"ftp": 250, "weight": 70.5})
    assert patch_a.status_code == 200, f"PATCH profile failed: {patch_a.text}"
    assert patch_a.json()["ftp"] == 250
    assert patch_a.json()["weight"] == 70.5

    # 4. Create User B directly in DB
    uid_b = str(uuid.uuid4())[:8]
    email_b = f"athlete_{uid_b}@test.local"
    user_b = User(email=email_b, hashed_password="hashed_password_placeholder")
    db.add(user_b)
    db.commit()
    db.refresh(user_b)

    token_b = create_access_token(data={"sub": str(user_b.id)})
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 5. Isolation Check: User B must NOT see User A's profile data
    get_b = client.get("/api/athlete/profile", headers=headers_b)
    assert get_b.status_code == 200
    assert get_b.json()["ftp"] is None
    assert get_b.json()["weight"] is None

    # 6. Validation Check: Negative values must be rejected by Pydantic
    patch_fail = client.patch("/api/athlete/profile", headers=headers_b, json={"ftp": -10})
    assert patch_fail.status_code == 422, "Pydantic should reject negative FTP"

    db.close()
