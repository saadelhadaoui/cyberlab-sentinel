from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.machine import Machine


def get_machine_inventory(db: Session) -> list[dict]:
    """
    Get all machines from the database inventory.

    Args:
        db: Database session

    Returns:
        List of machine dictionaries
    """
    machines = db.scalars(select(Machine).order_by(Machine.hostname)).all()
    return [
        {
            "id": machine.id,
            "hostname": machine.hostname,
            "ip_address": machine.ip_address,
            "operating_system": machine.operating_system,
            "owner": machine.owner,
            "status": machine.status,
            "created_at": machine.created_at,
        }
        for machine in machines
    ]


def get_machine_by_id(db: Session, machine_id: int) -> Machine | None:
    """Get a machine by its ID."""
    return db.get(Machine, machine_id)


def get_machine_by_hostname(db: Session, hostname: str) -> Machine | None:
    """Get a machine by its hostname."""
    return db.scalar(select(Machine).where(Machine.hostname == hostname))
