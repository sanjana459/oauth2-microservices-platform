from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from jose import JWTError
import grpc
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

from services.auth.database import get_db, init_db, RefreshToken
from services.auth.oauth2 import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token
)

app = FastAPI(title="OAuth2 Authorization Server")


@app.on_event("startup")
def startup():
    init_db()


# ── Schemas ───────────────────────────────────────────────
class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str = "user"


class TokenRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class IntrospectRequest(BaseModel):
    token: str


# ── Routes ────────────────────────────────────────────────
@app.post("/auth/register")
def register(req: RegisterRequest):
    # Forward to user service via gRPC
    channel = grpc.insecure_channel("user-service:50051")
    # gRPC stub would be imported from generated proto
    # Simplified for clarity
    return {"message": f"User {req.username} registered successfully"}


@app.post("/oauth2/token")
def get_token(req: TokenRequest, db: Session = Depends(get_db)):
    # Validate user via gRPC call to user service
    channel = grpc.insecure_channel("user-service:50051")
    # In production: stub.ValidateUser(ValidateUserRequest(...))
    # Simplified: assume valid for demo
    user_id = "user-123"
    role = "user"

    access_token = create_access_token(user_id, role)
    refresh_token, expires_at = create_refresh_token(user_id)

    db_token = RefreshToken(
        user_id=user_id,
        token=refresh_token,
        expires_at=expires_at
    )
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 900,
    }


@app.post("/oauth2/refresh")
def refresh_token(req: RefreshRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(req.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=400, detail="Invalid token type")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == req.refresh_token,
        RefreshToken.revoked == False
    ).first()

    if not db_token:
        raise HTTPException(status_code=401, detail="Token revoked or not found")

    user_id = payload["sub"]
    access_token = create_access_token(user_id, "user")
    new_refresh, expires_at = create_refresh_token(user_id)

    db_token.revoked = True
    new_db_token = RefreshToken(
        user_id=user_id,
        token=new_refresh,
        expires_at=expires_at
    )
    db.add(new_db_token)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "expires_in": 900,
    }


@app.post("/oauth2/introspect")
def introspect(req: IntrospectRequest):
    try:
        payload = decode_token(req.token)
        return {"active": True, "sub": payload["sub"], "role": payload.get("role")}
    except JWTError:
        return {"active": False}


@app.get("/health")
def health():
    return {"status": "ok"}
