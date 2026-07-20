HEADER_WEIGHTS = {
    "Content-Security-Policy": 25,
    "Strict-Transport-Security": 25,
    "X-Frame-Options": 15,
    "X-Content-Type-Options": 15,
    "Referrer-Policy": 10,
    "Permissions-Policy": 10,
}


def _header_status(header: str, value: str | None) -> tuple[str, str]:
    if value is None:
        return "missing", "Header is not set"
    normalized = value.strip().lower()
    if not normalized:
        return "weak", "Header has an empty value"
    if header == "Strict-Transport-Security" and (
        "max-age=" not in normalized or "max-age=0" in normalized
    ):
        return "weak", "HSTS must use a positive max-age"
    if header == "X-Content-Type-Options" and normalized != "nosniff":
        return "weak", "Expected the nosniff directive"
    if header == "X-Frame-Options" and normalized not in {"deny", "sameorigin"}:
        return "weak", "Expected DENY or SAMEORIGIN"
    if header == "Referrer-Policy" and normalized == "unsafe-url":
        return "weak", "unsafe-url can disclose sensitive URL data"
    if header == "Content-Security-Policy" and "default-src" not in normalized:
        return "weak", "Policy does not define a default-src fallback"
    return "ok", "Header is configured with an effective value"


def check_security_headers(headers: dict[str, str]) -> dict:
    normalized_headers = {key.lower(): value for key, value in headers.items()}
    findings = []
    score = 0.0
    for header, weight in HEADER_WEIGHTS.items():
        status, note = _header_status(header, normalized_headers.get(header.lower()))
        if status == "ok":
            score += weight
        elif status == "weak":
            score += weight / 2
        findings.append(
            {
                "header": header,
                "status": status,
                "weight": weight,
                "value": normalized_headers.get(header.lower()),
                "note": note,
            }
        )

    rounded_score = round(score)
    grade = (
        "A"
        if rounded_score >= 90
        else "B"
        if rounded_score >= 80
        else "C"
        if rounded_score >= 70
        else "D"
        if rounded_score >= 60
        else "F"
    )
    present_headers = [item["header"] for item in findings if item["status"] == "ok"]
    weak_headers = [item["header"] for item in findings if item["status"] == "weak"]
    missing_headers = [item["header"] for item in findings if item["status"] == "missing"]

    return {
        "score": rounded_score,
        "grade": grade,
        "present_headers": present_headers,
        "weak_headers": weak_headers,
        "missing_headers": missing_headers,
        "actionable_headers": [*missing_headers, *weak_headers],
        "findings": findings,
        "status": "pass" if rounded_score >= 80 else "needs_improvement",
    }
