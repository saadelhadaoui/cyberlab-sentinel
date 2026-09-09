from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_collector_key
from app.models.log_event import LogEvent
from app.models.user import User
from app.schemas.event_schema import EventBatchInput
from app.services.event_ingestion import ingest_event_batch
from app.services.machine_resolver import resolve_machine
from app.services.machine_service import record_machine_heartbeat

router = APIRouter()


def _serialize_event(event: LogEvent) -> dict:
    return {
        "id": event.id,
        "machine_id": event.machine_id,
        "source_type": event.source_type,
        "event_type": event.event_type,
        "severity": event.severity,
        "source_ip": event.source_ip,
        "destination_ip": event.destination_ip,
        "hostname": event.hostname,
        "username": event.username,
        "raw_message": event.raw_message,
        "data": event.event_data,
        "occurred_at": event.occurred_at,
    }


@router.get("/")
def list_events(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = Query(100, ge=1, le=500),
    source_type: str | None = None,
    event_type: str | None = None,
    machine_id: int | None = None,
):
    query = select(LogEvent).order_by(desc(LogEvent.occurred_at)).limit(limit)
    if source_type and source_type.strip():
        query = query.where(LogEvent.source_type.ilike(f"%{source_type.strip()}%"))
    if event_type and event_type.strip():
        query = query.where(LogEvent.event_type.ilike(f"%{event_type.strip()}%"))
    if machine_id:
        query = query.where(LogEvent.machine_id == machine_id)
    events = db.scalars(query).all()
    return {"items": [_serialize_event(event) for event in events]}


@router.post("/ingest")
def ingest_events(
    payload: EventBatchInput,
    db: Session = Depends(get_db),
    collector_key: str = Depends(require_collector_key),
):
    machine = resolve_machine(db, payload.machine)
    if not machine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Register the collector machine before sending events",
        )
    record_machine_heartbeat(machine)
    stored_events, alerts = ingest_event_batch(db, machine, payload)
    return {
        "accepted": len(stored_events),
        "event_ids": [event.id for event in stored_events],
        "alerts": [
            {"id": alert.id, "rule_id": alert.rule_id, "severity": alert.severity}
            for alert in alerts
        ],
    }
