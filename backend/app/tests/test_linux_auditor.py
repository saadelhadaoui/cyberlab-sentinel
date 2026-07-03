from app.services.linux_auditor import run_linux_hardening_audit


def test_linux_audit_placeholder_has_score():
    result = run_linux_hardening_audit("lab-pc-01")
    assert result["score"] == 75
