import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, status

from app.config import (
    FERNET_KEY,
    JWT_ALGORITHM,
    JWT_EXPIRE_MINUTES,
    JWT_SECRET,
    VIN_HMAC_KEY,
)

_fernet = Fernet(FERNET_KEY.encode())


# ---------- Passwords (bcrypt) ----------

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:  # e.g. password longer than bcrypt's 72-byte limit
        return False


# ---------- JWT ----------

def create_token(user_id: int, role: str, expires_minutes: int | None = None) -> str:
    minutes = JWT_EXPIRE_MINUTES if expires_minutes is None else expires_minutes
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # PyJWT requires sub to be a string
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],  # pin the algorithm; never trust the token's header
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session expired, please log in again")
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid authentication token")


# ---------- Field encryption (Fernet) ----------

def encrypt(text: str) -> str:
    return _fernet.encrypt(text.encode("utf-8")).decode("utf-8")


def decrypt(token: str) -> str:
    try:
        return _fernet.decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Could not decrypt value (wrong FERNET_KEY or corrupted data)") from exc


# ---------- VIN lookup hash (HMAC-SHA256) ----------

def normalize_vin(vin: str) -> str:
    return vin.strip().upper()


def compute_vin_hmac(vin: str) -> str:
    return hmac.new(
        VIN_HMAC_KEY.encode("utf-8"),
        normalize_vin(vin).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()  # 64 hex chars, matches vehicles.vin_lookup_hash String(64)