from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_collector_key
from app.models.machine import Machine
from app.models.user import User
from app.schemas.machine_schema import MachineCreate, MachineRead
from app.services.machine_resolver import resolve_machine
from app.services.machine_service import (
    get_connectivity_status,
    record_machine_heartbeat,
    serialize_machine,
)

router = APIRouter()


@router.get("/")
def list_machines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status_filter: str | None = Query(None, description="Filter by status"),
    hostname: str | None = Query(None, description="Filter by hostname"),
):
    query = select(Machine).order_by(Machine.hostname)

    if status_filter:
        query = query.where(Machine.status == status_filter)
    if hostname:
        query = query.where(Machine.hostname.ilike(f"%{hostname}%"))

    # Get total count before pagination
    total = len(db.scalars(query).all())

    machines = db.scalars(query.offset((page - 1) * page_size).limit(page_size)).all()

    now = datetime.utcnow()
    return {
        "message": "Machines loaded from inventory",
        "items": [serialize_machine(machine, now) for machine in machines],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size,
        },
    }


@router.post("/")
def create_machine(
    payload: MachineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    machine = Machine(
        hostname=payload.hostname,
        ip_address=payload.ip_address,
        operating_system=payload.operating_system,
        owner=payload.owner,
        status=payload.status,
    )
    db.add(machine)
    try:
        db.commit()
    except IntegrityError as err:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Machine with this hostname already exists",
        ) from err
    db.refresh(machine)
    return MachineRead.model_validate(machine).model_dump()


@router.post("/collector/{machine_identifier}/heartbeat")
def collector_heartbeat(
    machine_identifier: str,
    db: Session = Depends(get_db),
    collector_key: str = Depends(require_collector_key),
):
    machine = resolve_machine(db, machine_identifier)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    record_machine_heartbeat(machine)
    db.commit()
    db.refresh(machine)
    return {
        "machine": machine.hostname,
        "connectivity_status": get_connectivity_status(machine),
        "last_check": machine.last_seen_at,
    }
