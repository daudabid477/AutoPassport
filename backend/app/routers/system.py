import logging
import socket
import socket

from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import SERVER_IP
from app.database import get_db
from app.schemas.common import ok

router = APIRouter()
logger = logging.getLogger("uvicorn.error")

@router.get("/health")
def health(db: Session = Depends(get_db)):
    # SERVER_IP comes from .env: gethostbyname() returns 127.0.1.1 on Ubuntu.
    try:
        db.execute(text("SELECT 1"))  # text() is required in SQLAlchemy 2.0
        database = True
    except Exception:
        database = False  # DB down: report it, still answer 200
    return ok({
        "hostname": socket.gethostname(),
        "ip": SERVER_IP,
        "database": database,
    })


@router.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    real_ip = request.headers.get("x-real-ip")
    # ::1 is IPv6 localhost, so it must count as local too.
    connection = "local" if client_ip in ("127.0.0.1", "::1", SERVER_IP) else "remote"
    logger.info("whoami client=%s x-real-ip=%s", client_ip, real_ip)
    return ok({
        "client_ip": client_ip,
        "x_real_ip": real_ip,
        "server_ip": SERVER_IP,
        "connection": connection,
    })


# TEMP: remove before final submission (only here to capture the 500 evidence)
@router.get("/debug/error")
def debug_error():
    raise RuntimeError("test")
