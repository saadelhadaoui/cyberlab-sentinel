from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.machine import Machine


def get_connectivity_status(machine: Machine, now: datetime | None = None) -> str:
    """Return live collector status independently of the inventory state."""
    if machine.status == "maintenance":
        return "attention"
    if machine.status != "active" or machine.last_seen_at is None:
        return "offline"

    cutoff = (now or datetime.utcnow()) - timedelta(
        seconds=settings.machine_offline_after_seconds
    )
    return "online" if machine.last_seen_at >= cutoff else "offline"


def record_machine_heartbeat(machine: Machine, now: datetime | None = None) -> None:
    machine.last_seen_at = now or datetime.utcnow()


def serialize_machine(machine: Machine, now: datetime | None = None) -> dict:
    return {
        "id": machine.id,
        "hostname": machine.hostname,
        "ip_address": machine.ip_address,
        "os": machine.operating_system,
        "owner": machine.owner,
        "status": machine.status,
        "connectivity_status": get_connectivity_status(machine, now),
        "last_check": machine.last_seen_at,
        "created_at": machine.created_at,
    }


def get_machine_inventory(db: Session) -> list[dict]:
    """
    Get all machines from the database inventory.

    Args:
        db: Database session

    Returns:
        List of machine dictionaries
    """
    machines = db.scalars(select(Machine).order_by(Machine.hostname)).all()
    now = datetime.utcnow()
    return [serialize_machine(machine, now) for machine in machines]


def get_machine_by_id(db: Session, machine_id: int) -> Machine | None:
    """Get a machine by its ID."""
    return db.get(Machine, machine_id)


def get_machine_by_hostname(db: Session, hostname: str) -> Machine | None:
    """Get a machine by its hostname."""
    return db.scalar(select(Machine).where(Machine.hostname == hostname))
