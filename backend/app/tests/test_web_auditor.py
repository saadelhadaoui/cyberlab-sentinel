from app.services.web_auditor import check_security_headers


def test_check_security_headers_reports_missing_headers():
    result = check_security_headers({"X-Frame-Options": "DENY"})
    assert result["score"] == 15
    assert "Content-Security-Policy" in result["missing_headers"]


def test_check_security_headers_detects_weak_values():
    result = check_security_headers(
        {
            "Strict-Transport-Security": "max-age=0",
            "X-Content-Type-Options": "invalid",
            "X-Frame-Options": "ALLOWALL",
        }
    )

    assert result["grade"] == "F"
    assert "Strict-Transport-Security" in result["weak_headers"]
    assert any(
        finding["status"] == "weak"
        for finding in result["findings"]
        if finding["header"] == "X-Frame-Options"
    )
