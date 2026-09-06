from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from app.config import settings
from app.models import Alert, LinuxAudit, LogEvent, Machine, ResponseAction

COLLECTOR_HEADERS = {"X-Collector-Key": settings.collector_api_key}


class TestMachineRoutes:
    def test_list_machines(self, client: TestClient, auth_headers, test_machine):
        response = client.get("/api/v1/machines/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1
        assert any(m["hostname"] == test_machine.hostname for m in data["items"])
        machine = next(m for m in data["items"] if m["hostname"] == test_machine.hostname)
        assert machine["connectivity_status"] == "offline"
        assert machine["last_check"] is None

    def test_heartbeat_marks_machine_online(self, client, auth_headers, test_machine):
        heartbeat = client.post(
            f"/api/v1/machines/collector/{test_machine.hostname}/heartbeat",
            headers=COLLECTOR_HEADERS,
        )
        response = client.get("/api/v1/machines/", headers=auth_headers)
        machine = next(
            item for item in response.json()["items"] if item["id"] == test_machine.id
        )

        assert heartbeat.status_code == 200
        assert heartbeat.json()["connectivity_status"] == "online"
        assert machine["connectivity_status"] == "online"
        assert machine["last_check"] is not None

    def test_stale_heartbeat_marks_machine_offline(
        self, client, auth_headers, db_session, test_machine
    ):
        test_machine.last_seen_at = datetime.utcnow() - timedelta(
            seconds=settings.machine_offline_after_seconds + 1
        )
        db_session.commit()

        response = client.get("/api/v1/machines/", headers=auth_headers)
        machine = next(
            item for item in response.json()["items"] if item["id"] == test_machine.id
        )

        assert machine["connectivity_status"] == "offline"

    def test_heartbeat_requires_collector_key(self, client, test_machine):
        response = client.post(
            f"/api/v1/machines/collector/{test_machine.hostname}/heartbeat"
        )

        assert response.status_code == 401

    def test_delete_machine_requires_admin(self, client, auth_headers, db_session, test_machine):
        response = client.delete(
            f"/api/v1/machines/{test_machine.id}", headers=auth_headers
        )

        assert response.status_code == 403
        assert db_session.get(Machine, test_machine.id) is not None

    def test_delete_machine_preserves_telemetry(
        self,
        client,
        admin_headers,
        db_session,
        test_machine,
        test_log_event,
        test_linux_audit,
    ):
        machine_id = test_machine.id
        hostname = test_machine.hostname
        alert = Alert(
            machine_id=machine_id,
            title="Machine alert",
            severity="medium",
            description="Historical machine alert",
        )
        action = ResponseAction(
            machine_id=machine_id,
            action_type="block_ip",
            target="203.0.113.10",
            reason="Test response action",
            requested_by="admin",
        )
        db_session.add_all([alert, action])
        db_session.commit()
        alert_id = alert.id
        action_id = action.id

        response = client.delete(
            f"/api/v1/machines/{machine_id}", headers=admin_headers
        )
        db_session.expire_all()

        assert response.status_code == 200
        assert response.json()["hostname"] == hostname
        assert db_session.get(Machine, machine_id) is None
        assert db_session.get(LogEvent, test_log_event.id).machine_id is None
        assert db_session.get(Alert, alert_id).machine_id is None
        assert db_session.get(LinuxAudit, test_linux_audit.id).machine_id is None
        assert db_session.get(ResponseAction, action_id) is None

    def test_delete_missing_machine(self, client, admin_headers):
        response = client.delete("/api/v1/machines/999999", headers=admin_headers)

        assert response.status_code == 404

    def test_create_machine(self, client: TestClient, auth_headers):
        response = client.post(
            "/api/v1/machines/",
            headers=auth_headers,
            json={
                "hostname": "new-machine",
                "ip_address": "10.0.0.1",
                "operating_system": "Ubuntu",
                "owner": "tester",
                "status": "active",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["hostname"] == "new-machine"
        assert data["ip_address"] == "10.0.0.1"

    def test_create_duplicate_machine(self, client: TestClient, auth_headers, test_machine):
        response = client.post(
            "/api/v1/machines/",
            headers=auth_headers,
            json={
                "hostname": test_machine.hostname,
                "ip_address": "10.0.0.2",
                "operating_system": "Linux",
            },
        )
        assert response.status_code == 409


class TestLogRoutes:
    def test_log_status(self, client: TestClient, auth_headers):
        response = client.get("/api/v1/logs/", headers=auth_headers)
        assert response.status_code == 200
        assert "message" in response.json()

    def test_analyze_logs(self, client: TestClient, auth_headers, test_machine):
        ssh_log = """Jul 17 10:00:01 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:02 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:03 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:04 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:05 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:06 testhost sshd[1234]: Failed password for testuser from 192.168.1.100 port 22 ssh2
Jul 17 10:00:07 testhost sshd[1234]: Accepted password for testuser from 192.168.1.100 port 22 ssh2"""
        response = client.post(
            "/api/v1/logs/analyze",
            headers=auth_headers,
            json={"content": ssh_log, "machine": test_machine.hostname},
        )
        assert response.status_code == 200
        data = response.json()
        assert "events" in data
        assert "alerts" in data
        assert len(data["events"]) == 7
        assert len(data["alerts"]) >= 1


class TestAlertRoutes:
    def test_list_alerts(self, client: TestClient, auth_headers, test_alert):
        response = client.get("/api/v1/alerts/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1

    def test_resolve_alert(self, client: TestClient, auth_headers, test_alert):
        response = client.patch(
            f"/api/v1/alerts/{test_alert.id}", headers=auth_headers, json={"is_resolved": True}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_resolved"] is True


class TestDashboardRoutes:
    def test_dashboard_stats(
        self, client: TestClient, auth_headers, test_machine, test_alert, test_log_event
    ):
        response = client.get("/api/v1/dashboard/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "machines" in data
        assert "open_alerts" in data
        assert "critical_alerts" in data
        assert "average_security_score" in data


class TestReportRoutes:
    def test_list_reports(self, client: TestClient, auth_headers, test_report):
        response = client.get("/api/v1/reports/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1

    def test_create_report(self, client: TestClient, auth_headers):
        response = client.post(
            "/api/v1/reports/generate",
            headers=auth_headers,
            json={
                "title": "New Report",
                "scope": "all",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "New Report"


class TestRecommendationRoutes:
    def test_list_recommendations(self, client: TestClient, auth_headers, test_recommendation):
        response = client.get("/api/v1/recommendations/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1


class TestWebAuditRoutes:
    def test_web_audit_status(self, client: TestClient, auth_headers):
        response = client.get("/api/v1/web-audits/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Web security audit endpoint ready"


class TestLinuxAuditRoutes:
    def test_linux_audit_status(self, client: TestClient, auth_headers):
        response = client.get("/api/v1/linux-audits/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Linux audit accepts submitted command and config evidence"
        assert "checks" in data
