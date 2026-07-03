from app.services.detection_engine import detect_bruteforce


def test_detect_bruteforce_threshold():
    events = [{"event_type": "failed_password", "source_ip": "192.0.2.10"} for _ in range(6)]
    alerts = detect_bruteforce(events)
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "high"
