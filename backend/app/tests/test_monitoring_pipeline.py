from app.config import settings

COLLECTOR_HEADERS = {"X-Collector-Key": settings.collector_api_key}


def test_collector_ingests_events_and_creates_configured_alert(client, test_machine):
    lines = [
        f"Jul 20 12:00:0{index} test-machine sshd[10{index}]: "
        "Failed password for analyst from 203.0.113.10 port 22 ssh2"
        for index in range(6)
    ]
    response = client.post(
        "/api/v1/events/ingest",
        headers=COLLECTOR_HEADERS,
        json={
            "machine": test_machine.hostname,
            "events": [{"source_type": "auth", "raw_message": line} for line in lines],
        },
    )

    assert response.status_code == 200
    assert response.json()["accepted"] == 6
    assert response.json()["alerts"][0]["rule_id"] == "ssh_brute_force"


def test_event_inventory_requires_user_authentication(client, auth_headers, test_machine):
    client.post(
        "/api/v1/events/ingest",
        headers=COLLECTOR_HEADERS,
        json={
            "machine": test_machine.hostname,
            "events": [{"source_type": "generic", "raw_message": "collector heartbeat"}],
        },
    )

    unauthorized = client.get("/api/v1/events/")
    response = client.get("/api/v1/events/", headers=auth_headers)

    assert unauthorized.status_code == 401
    assert response.status_code == 200
    assert response.json()["items"][0]["raw_message"] == "collector heartbeat"


def test_imports_cis_json_report(client, auth_headers, test_machine):
    response = client.post(
        "/api/v1/linux-audits/import",
        headers=auth_headers,
        json={
            "version": "1.0",
            "cis_benchmark": "CIS Debian Linux",
            "timestamp": "2026-07-20T12:00:00Z",
            "hostname": test_machine.hostname,
            "os_id": "debian",
            "os_version": "13",
            "summary": {
                "total": 2,
                "pass": 1,
                "fail": 1,
                "warn": 0,
                "skip": 0,
                "score_percent": 50,
                "level1_score": 50,
                "level2_score": None,
            },
            "sections": [
                {
                    "name": "Access",
                    "pass": 1,
                    "fail": 1,
                    "warn": 0,
                    "skip": 0,
                    "score_percent": 50,
                }
            ],
            "controls": [
                {
                    "id": "5.1",
                    "section": "Access",
                    "title": "SSH root login disabled",
                    "level": 1,
                    "scored": True,
                    "status": "fail",
                    "evidence": "PermitRootLogin yes",
                    "remediation": "Set PermitRootLogin no",
                }
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["source"] == "cis_json"
    assert response.json()["score"] == 50
    assert response.json()["summary"]["failed"] == 1


def test_response_action_requires_admin_approval(
    client,
    auth_headers,
    admin_headers,
    test_machine,
    test_alert,
    monkeypatch,
):
    proposed = client.post(
        "/api/v1/response-actions/",
        headers=auth_headers,
        json={
            "machine_id": test_machine.id,
            "alert_id": test_alert.id,
            "action_type": "block_ip",
            "target": "203.0.113.10",
            "reason": "Contain repeated authentication attacks",
        },
    )
    action_id = proposed.json()["id"]

    analyst_decision = client.patch(
        f"/api/v1/response-actions/{action_id}/decision",
        headers=auth_headers,
        json={"approved": True},
    )
    approved = client.patch(
        f"/api/v1/response-actions/{action_id}/decision",
        headers=admin_headers,
        json={"approved": True},
    )
    monkeypatch.setattr(settings, "response_actions_enabled", True)
    collector_queue = client.get(
        f"/api/v1/response-actions/collector/{test_machine.hostname}",
        headers=COLLECTOR_HEADERS,
    )

    assert proposed.status_code == 201
    assert proposed.json()["status"] == "pending"
    assert analyst_decision.status_code == 403
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    assert collector_queue.json()["items"][0]["id"] == action_id

    completed = client.post(
        f"/api/v1/response-actions/{action_id}/complete",
        headers=COLLECTOR_HEADERS,
        json={"success": True, "result": "ufw rule added"},
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"
