from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

app = FastAPI(
    title="CyberLab Sentinel API",
    description="Defensive cybersecurity supervision platform for authorized lab use.",
    version="0.1.0",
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

app.include_router(auth_routes.router, prefix="/api/auth", tags=["auth"])
app.include_router(machine_routes.router, prefix="/api/machines", tags=["machines"])
app.include_router(log_routes.router, prefix="/api/logs", tags=["logs"])
app.include_router(alert_routes.router, prefix="/api/alerts", tags=["alerts"])
app.include_router(web_audit_routes.router, prefix="/api/web-audits", tags=["web audits"])
app.include_router(linux_audit_routes.router, prefix="/api/linux-audits", tags=["linux audits"])
app.include_router(recommendation_routes.router, prefix="/api/recommendations", tags=["recommendations"])
app.include_router(dashboard_routes.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(report_routes.router, prefix="/api/reports", tags=["reports"])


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
