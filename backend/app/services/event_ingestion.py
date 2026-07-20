from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models.log_event import LogEvent
from app.models.machine import Machine
from app.schemas.event_schema import EventBatchInput, EventInput
from app.services.log_analyzer import parse_auth_log_line
from app.services.rule_engine import evaluate_configured_rules


def ingest_event_batch(
    db: Session,
    machine: Machine,
    payload: EventBatchInput,
) -> tuple[list[LogEvent], list]:
    stored_events = [_build_event(machine, event) for event in payload.events]
    db.add_all(stored_events)
    db.commit()
    for event in stored_events:
        db.refresh(event)
    alerts = evaluate_configured_rules(db, stored_events)
    return stored_events, alerts


def _build_event(machine: Machine, submitted: EventInput) -> LogEvent:
    parsed: dict[str, Any] = {}
    if submitted.source_type == "auth":
        parsed = parse_auth_log_line(submitted.raw_message) or {}

    event_type = submitted.event_type or parsed.get("event_type") or "raw_event"
    hostname = submitted.hostname or parsed.get("host") or machine.hostname
    event_data = {**submitted.data, **parsed}
    return LogEvent(
        machine_id=machine.id,
        source_type=submitted.source_type,
        event_type=event_type,
        severity=submitted.severity,
        source_ip=submitted.source_ip or parsed.get("source_ip"),
        destination_ip=submitted.destination_ip,
        hostname=hostname,
        username=submitted.username or parsed.get("username"),
        raw_message=submitted.raw_message,
        event_data=event_data,
        occurred_at=submitted.occurred_at or datetime.utcnow(),
    )
