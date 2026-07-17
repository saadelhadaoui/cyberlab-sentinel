from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.machine import Machine


def resolve_machine(db: Session, machine_identifier: str) -> Machine | None:
    """
    Resolve a machine by ID, hostname, or IP address.

    Args:
        db: Database session
        machine_identifier: Machine ID (int), hostname, or IP address

    Returns:
        Machine object if found, None otherwise
    """
    if machine_identifier.isdigit():
        return db.get(Machine, int(machine_identifier))

    stmt = select(Machine).where(
        (Machine.hostname == machine_identifier) | (Machine.ip_address == machine_identifier)
    )
    return db.scalar(stmt)
