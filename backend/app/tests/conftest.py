import os
import secrets

# Disable rate limiting for tests
os.environ["DISABLE_RATE_LIMIT"] = "1"
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ["SECRET_KEY"] = secrets.token_hex(32)
os.environ["COLLECTOR_API_KEY"] = secrets.token_hex(32)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import (
    Alert,
    LinuxAudit,
    LogEvent,
    Machine,
    Recommendation,
    Report,
    User,
    WebAudit,
)
from app.utils.password_hashing import hash_password

SQLALCHEMY_DATABASE_URL = os.environ["DATABASE_URL"]

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    # Disable rate limiting for tests
    app.state.limiter.enabled = False

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    app.state.limiter.enabled = True


@pytest.fixture
def test_user(db_session):
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("testpass"),
        role="analyst",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_user(db_session):
    user = User(
        username="admin",
        email="admin@example.com",
        hashed_password=hash_password("adminpass"),
        role="admin",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(client, test_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "testpass"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "adminpass"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_machine(db_session):
    machine = Machine(
        hostname="test-machine",
        ip_address="192.168.1.100",
        operating_system="Ubuntu 22.04",
        owner="testuser",
    )
    db_session.add(machine)
    db_session.commit()
    db_session.refresh(machine)
    return machine


@pytest.fixture
def test_log_event(db_session, test_machine):
    event = LogEvent(
        machine_id=test_machine.id,
        event_type="failed_password",
        source_ip="192.168.1.1",
        username="testuser",
        raw_message="Failed password for testuser from 192.168.1.1",
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


@pytest.fixture
def test_alert(db_session):
    alert = Alert(
        title="Test Alert",
        severity="high",
        source_ip="192.168.1.1",
        description="Test alert description",
    )
    db_session.add(alert)
    db_session.commit()
    db_session.refresh(alert)
    return alert


@pytest.fixture
def test_recommendation(db_session):
    rec = Recommendation(
        category="ssh",
        title="Disable root login",
        description="Disable root SSH login for security",
        priority="high",
    )
    db_session.add(rec)
    db_session.commit()
    db_session.refresh(rec)
    return rec


@pytest.fixture
def test_web_audit(db_session):
    audit = WebAudit(
        target_url="https://example.com",
        score=85,
        missing_headers="X-Frame-Options, Content-Security-Policy",
    )
    db_session.add(audit)
    db_session.commit()
    db_session.refresh(audit)
    return audit


@pytest.fixture
def test_linux_audit(db_session, test_machine):
    audit = LinuxAudit(
        machine_id=test_machine.id,
        score=75,
        findings="Root login enabled, password auth enabled",
    )
    db_session.add(audit)
    db_session.commit()
    db_session.refresh(audit)
    return audit


@pytest.fixture
def test_report(db_session, test_user):
    report = Report(
        title="Test Report",
        summary="Test report summary",
        file_path="/reports/test.pdf",
        generated_by=test_user.username,
    )
    db_session.add(report)
    db_session.commit()
    db_session.refresh(report)
    return report
