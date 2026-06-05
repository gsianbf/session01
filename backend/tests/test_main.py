import jwt
from fastapi.testclient import TestClient

from backend.main import ACCESS_TOKEN_EXPIRE_SECONDS, ALGORITHM, JWT_SECRET, app

client = TestClient(app)


def test_issue_token_with_valid_credentials() -> None:
    response = client.post("/token", json={"username": "admin", "password": "admin123"})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == ACCESS_TOKEN_EXPIRE_SECONDS
    assert body["access_token"]

    payload = jwt.decode(body["access_token"], JWT_SECRET, algorithms=[ALGORITHM])
    assert payload["sub"] == "admin"
    assert payload["type"] == "access"


def test_issue_token_with_invalid_credentials() -> None:
    response = client.post("/token", json={"username": "admin", "password": "wrong"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_refresh_token_returns_new_access_token() -> None:
    original = client.post("/token", json={"username": "admin", "password": "admin123"}).json()["access_token"]

    response = client.post("/refresh", json={"token": original})

    assert response.status_code == 200
    refreshed = response.json()["access_token"]
    assert refreshed != original
