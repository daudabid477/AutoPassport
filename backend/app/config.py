import os
from pathlib import Path

from cryptography.fernet import Fernet
from dotenv import load_dotenv

# config.py -> app/ -> backend/ -> autopassport/ (where .env lives)
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required setting {name!r} (expected in {ENV_PATH})")
    return value


DATABASE_URL = _required("DATABASE_URL")
JWT_SECRET = _required("JWT_SECRET")
FERNET_KEY = _required("FERNET_KEY")
VIN_HMAC_KEY = _required("VIN_HMAC_KEY")

SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").strip().lower() == "true"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "20"))
JWT_ALGORITHM = "HS256"

# Fail at startup, not on the first request, if the Fernet key is malformed.
try:
    Fernet(FERNET_KEY)
except Exception as exc:
    raise RuntimeError("FERNET_KEY in .env is not a valid Fernet key") from exc