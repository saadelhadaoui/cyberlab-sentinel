from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.machine import Machine
from app.models.user import User
from app.schemas.machine_schema import MachineCreate, MachineRead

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

    return {
        "message": "Machines loaded from inventory",
        "items": [
            {
                "id": machine.id,
                "hostname": machine.hostname,
                "ip_address": machine.ip_address,
                "os": machine.operating_system,
                "owner": machine.owner,
                "status": machine.status,
                "created_at": machine.created_at,
            }
            for machine in machines
        ],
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
