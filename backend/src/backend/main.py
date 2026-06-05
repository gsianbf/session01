import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

ACCESS_TOKEN_EXPIRE_SECONDS = 300
ALGORITHM = "HS256"
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production-min-32-bytes")
VALID_USERNAME = "admin"
VALID_PASSWORD = "admin123"

app = FastAPI(title="JWT Backend API")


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
    payload = {"sub": subject, "exp": expires_at, "type": "access"}
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


@app.post("/token", response_model=TokenResponse)
def generate_token(credentials: LoginRequest) -> TokenResponse:
    if credentials.username != VALID_USERNAME or credentials.password != VALID_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    return TokenResponse(access_token=create_access_token(credentials.username))


@app.post("/refresh", response_model=TokenResponse)
def refresh_token(data: TokenRefreshRequest) -> TokenResponse:
    try:
        payload = jwt.decode(data.token, JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from exc

    subject = payload.get("sub")
    if subject != VALID_USERNAME:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
        )

    return TokenResponse(access_token=create_access_token(subject))
