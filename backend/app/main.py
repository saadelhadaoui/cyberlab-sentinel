import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy.exc import IntegrityError

from app.routes import (
    alert_routes,
    auth_routes,
    dashboard_routes,
    linux_audit_routes,
    log_routes,
    machine_routes,
    recommendation_routes,
    report_routes,
    web_audit_routes,
)

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

API_V1_PREFIX = "/api/v1"

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting CyberLab Sentinel API")
    yield
    logger.info("Shutting down CyberLab Sentinel API")


app = FastAPI(
    title="CyberLab Sentinel API",
    description="Defensive cybersecurity supervision platform for authorized lab use.",
    version="0.1.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.method} {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": exc.errors()},
    )


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.error(f"Database integrity error on {request.method} {request.url}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Resource conflict", "error": str(exc.orig)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(
        f"Unhandled exception on {request.method} {request.url}: {exc}",
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix=f"{API_V1_PREFIX}/auth", tags=["auth"])
app.include_router(machine_routes.router, prefix=f"{API_V1_PREFIX}/machines", tags=["machines"])
app.include_router(log_routes.router, prefix=f"{API_V1_PREFIX}/logs", tags=["logs"])
app.include_router(alert_routes.router, prefix=f"{API_V1_PREFIX}/alerts", tags=["alerts"])
app.include_router(web_audit_routes.router, prefix=f"{API_V1_PREFIX}/web-audits", tags=["web audits"])
app.include_router(linux_audit_routes.router, prefix=f"{API_V1_PREFIX}/linux-audits", tags=["linux audits"])
app.include_router(recommendation_routes.router, prefix=f"{API_V1_PREFIX}/recommendations", tags=["recommendations"])
app.include_router(dashboard_routes.router, prefix=f"{API_V1_PREFIX}/dashboard", tags=["dashboard"])
app.include_router(report_routes.router, prefix=f"{API_V1_PREFIX}/reports", tags=["reports"])


@app.get("/")
def read_root():
    return {
        "name": "CyberLab Sentinel",
        "status": "running",
        "message": "Defensive cybersecurity supervision API",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
