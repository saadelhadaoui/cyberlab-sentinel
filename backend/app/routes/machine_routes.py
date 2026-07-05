from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.machine import Machine

router = APIRouter()


@router.get("/")
def list_machines(db: Session = Depends(get_db)):
    machines = db.scalars(select(Machine).order_by(Machine.hostname)).all()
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
    }
