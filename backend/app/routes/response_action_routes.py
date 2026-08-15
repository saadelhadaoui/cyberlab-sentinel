from datetime import datetime
from ipaddress import ip_address

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user, require_admin, require_collector_key
from app.models.alert import Alert
from app.models.machine import Machine
from app.models.response_action import ResponseAction
from app.models.user import User
from app.services.machine_resolver import resolve_machine
from app.services.machine_service import record_machine_heartbeat

router = APIRouter()


class ActionProposal(BaseModel):
    machine_id: int
    alert_id: int | None = None
    action_type: str = Field(pattern="^block_ip$")
    target: str
    reason: str = Field(min_length=5, max_length=2000)


class ActionDecision(BaseModel):
    approved: bool


class ActionCompletion(BaseModel):
    success: bool
    result: str = Field(max_length=10000)


def _serialize(action: ResponseAction) -> dict:
    return {
        "id": action.id,
        "alert_id": action.alert_id,
        "machine_id": action.machine_id,
        "action_type": action.action_type,
        "target": action.target,
        "reason": action.reason,
        "status": action.status,
        "requested_by": action.requested_by,
        "reviewed_by": action.reviewed_by,
        "result": action.result,
        "created_at": action.created_at,
        "reviewed_at": action.reviewed_at,
        "completed_at": action.completed_at,
    }


@router.get("/")
def list_actions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    actions = db.scalars(select(ResponseAction).order_by(desc(ResponseAction.created_at))).all()
    return {"items": [_serialize(action) for action in actions]}


@router.post("/", status_code=status.HTTP_201_CREATED)
def propose_action(
    payload: ActionProposal,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        target = str(ip_address(payload.target))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Target must be a valid IP address") from exc
    if not db.get(Machine, payload.machine_id):
        raise HTTPException(status_code=404, detail="Machine not found")
    if payload.alert_id and not db.get(Alert, payload.alert_id):
        raise HTTPException(status_code=404, detail="Alert not found")

    action = ResponseAction(
        machine_id=payload.machine_id,
        alert_id=payload.alert_id,
        action_type=payload.action_type,
        target=target,
        reason=payload.reason,
        requested_by=current_user.username,
    )
    db.add(action)
    db.commit()
    db.refresh(action)
    return _serialize(action)


@router.patch("/{action_id}/decision")
def decide_action(
    action_id: int,
    payload: ActionDecision,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    action = db.get(ResponseAction, action_id)
    if not action:
        raise HTTPException(status_code=404, detail="Response action not found")
    if action.status != "pending":
        raise HTTPException(status_code=409, detail="Response action was already reviewed")
    action.status = "approved" if payload.approved else "rejected"
    action.reviewed_by = admin.username
    action.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(action)
    return _serialize(action)


@router.get("/collector/{machine_identifier}")
def collector_actions(
    machine_identifier: str,
    db: Session = Depends(get_db),
    collector_key: str = Depends(require_collector_key),
):
    machine = resolve_machine(db, machine_identifier)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    record_machine_heartbeat(machine)
    db.commit()
    if not settings.response_actions_enabled:
        return {"enabled": False, "items": []}
    actions = db.scalars(
        select(ResponseAction).where(
            ResponseAction.machine_id == machine.id,
            ResponseAction.status == "approved",
        )
    ).all()
    return {"enabled": True, "items": [_serialize(action) for action in actions]}


@router.post("/{action_id}/complete")
def complete_action(
    action_id: int,
    payload: ActionCompletion,
    db: Session = Depends(get_db),
    collector_key: str = Depends(require_collector_key),
):
    action = db.get(ResponseAction, action_id)
    if not action or action.status != "approved":
        raise HTTPException(status_code=404, detail="Approved response action not found")
    action.status = "completed" if payload.success else "failed"
    action.result = payload.result
    action.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(action)
    return _serialize(action)
