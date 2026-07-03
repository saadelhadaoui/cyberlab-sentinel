from fastapi import APIRouter
from pydantic import BaseModel

from app.services.detection_engine import detect_bruteforce
from app.services.log_analyzer import analyze_auth_log

router = APIRouter()


class LogAnalysisRequest(BaseModel):
    content: str


@router.get("/")
def log_status():
    return {"message": "SSH log analysis endpoint ready"}


@router.post("/analyze")
def analyze_logs(payload: LogAnalysisRequest):
    events = analyze_auth_log(payload.content)
    alerts = detect_bruteforce(events)
    return {"events": events, "alerts": alerts}
