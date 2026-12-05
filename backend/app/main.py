from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models  # noqa: F401  (registers the tables on Base)
from app.database import Base, engine
from app.routers import admin, auth, system, vehicles
from app.schemas.common import fail


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:
        # Don't crash if PostgreSQL is down at startup; /health will report it.
        print(f"WARNING: could not create tables ({exc.__class__.__name__}). Is PostgreSQL running?")
    yield


app = FastAPI(title="AutoPassport API", version="1.0", lifespan=lifespan)


# ---------- Exception handlers: every error uses {"success", "data", "error"} ----------

@app.exception_handler(StarletteHTTPException)  # Starlette's, so unknown URLs (404) are covered too
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(exc.status_code, str(exc.detail)),
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)  # FastAPI defaults to 422; the spec wants 400
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    parts = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err["loc"] if p != "body") or "body"
        parts.append(f"{field}: {err['msg']}")
    return JSONResponse(status_code=400, content=fail(400, "; ".join(parts) or "Invalid request"))


@app.exception_handler(Exception)  # anything unexpected -> 500, no traceback sent to the client
async def unhandled_exception_handler(request: Request, exc: Exception):
    # uvicorn still prints the full traceback in the server terminal.
    return JSONResponse(status_code=500, content=fail(500, "Internal server error"))


# ---------- Routers ----------
# Every router is mounted under /api/v1, and each route writes its own full sub-path,
# e.g. @router.post("/auth/login") or @router.get("/vehicles/{vehicle_id}").

API_PREFIX = "/api/v1"
app.include_router(system.router, prefix=API_PREFIX, tags=["system"])
app.include_router(auth.router, prefix=API_PREFIX, tags=["auth"])
app.include_router(vehicles.router, prefix=API_PREFIX, tags=["vehicles"])
app.include_router(admin.router, prefix=API_PREFIX, tags=["admin"])