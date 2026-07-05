from app.services.linux_auditor import run_linux_hardening_audit


def test_linux_audit_scores_submitted_evidence():
    evidence = "\n".join(
        [
            "PermitRootLogin no",
            "PasswordAuthentication no",
            "MaxAuthTries 3",
            "Status: active",
            "440 /etc/sudoers",
            "640 /etc/shadow",
            "0 upgraded, 0 newly installed",
        ]
    )
    result = run_linux_hardening_audit("lab-pc-01", evidence)

    assert result["score"] == 100
    assert result["summary"]["failed"] == 0


def test_linux_audit_reports_missing_or_insecure_evidence():
    evidence = "\n".join(["PermitRootLogin yes", "Status: inactive", "644 /etc/sudoers"])
    result = run_linux_hardening_audit("lab-pc-01", evidence)

    assert result["score"] < 60
    assert result["summary"]["failed"] >= 2
