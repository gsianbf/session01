import os
import secrets
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

ACCESS_TOKEN_EXPIRE_SECONDS = 300
ALGORITHM = "HS256"
DEFAULT_JWT_SECRET = "change-me-in-production-min-32-bytes"
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"
JWT_SECRET = os.getenv("JWT_SECRET", DEFAULT_JWT_SECRET)
VALID_USERNAME = os.getenv("AUTH_USERNAME", DEFAULT_USERNAME)
VALID_PASSWORD = os.getenv("AUTH_PASSWORD", DEFAULT_PASSWORD)
APP_ENV = os.getenv("APP_ENV", "development").lower()

app = FastAPI(title="JWT Backend API")

if APP_ENV == "production" and (
    JWT_SECRET == DEFAULT_JWT_SECRET or VALID_USERNAME == DEFAULT_USERNAME or VALID_PASSWORD == DEFAULT_PASSWORD
):
    raise RuntimeError("Set strong JWT_SECRET, AUTH_USERNAME and AUTH_PASSWORD for production.")


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenRefreshRequest(BaseModel):
    token: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_SECONDS


def create_access_token(subject: str) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=ACCESS_TOKEN_EXPIRE_SECONDS)
    payload = {"sub": subject, "exp": expires_at, "type": "access", "jti": str(uuid.uuid4())}
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


@app.post("/token", response_model=TokenResponse)
def generate_token(credentials: LoginRequest) -> TokenResponse:
    username_is_valid = secrets.compare_digest(credentials.username, VALID_USERNAME)
    password_is_valid = secrets.compare_digest(credentials.password, VALID_PASSWORD)
    if not username_is_valid or not password_is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    return TokenResponse(access_token=create_access_token(credentials.username))


@app.post("/refresh", response_model=TokenResponse)
def refresh_token(data: TokenRefreshRequest) -> TokenResponse:
    try:
        payload = jwt.decode(data.token, JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
        ) from exc
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        ) from exc

    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
        )
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    return TokenResponse(access_token=create_access_token(subject))
