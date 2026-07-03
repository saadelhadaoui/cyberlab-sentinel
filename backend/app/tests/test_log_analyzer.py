from app.services.log_analyzer import analyze_auth_log


def test_analyze_auth_log_detects_failed_password():
    content = "Jan 1 host sshd[1]: Failed password for root from 192.0.2.10 port 22 ssh2"
    events = analyze_auth_log(content)
    assert events[0]["event_type"] == "failed_password"
    assert events[0]["source_ip"] == "192.0.2.10"
