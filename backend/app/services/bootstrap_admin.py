import logging

from sqlalchemy import or_, select

from app.config import settings
from app.database import SessionLocal
from app.models.user import User
from app.utils.password_hashing import hash_password

logger = logging.getLogger(__name__)


def ensure_bootstrap_admin() -> None:
    username = settings.bootstrap_admin_username
    email = settings.bootstrap_admin_email
    password = settings.bootstrap_admin_password
    if not username or not email or not password:
        return

    with SessionLocal() as db:
        existing = db.scalar(
            select(User).where(or_(User.username == username, User.email == email))
        )
        if existing:
            logger.info("Bootstrap administrator already exists")
            return

        db.add(
            User(
                username=username,
                email=email,
                hashed_password=hash_password(password),
                role="admin",
            )
        )
        db.commit()
        logger.info("Bootstrap administrator created")
