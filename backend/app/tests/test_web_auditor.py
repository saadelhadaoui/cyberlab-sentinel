from app.services.web_auditor import check_security_headers


def test_check_security_headers_reports_missing_headers():
    result = check_security_headers({"X-Frame-Options": "DENY"})
    assert result["score"] == 20
    assert "Content-Security-Policy" in result["missing_headers"]
