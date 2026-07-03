REQUIRED_SECURITY_HEADERS = [
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
]


def check_security_headers(headers: dict[str, str]) -> dict:
    normalized_headers = {key.lower(): value for key, value in headers.items()}
    missing_headers = [
        header for header in REQUIRED_SECURITY_HEADERS if header.lower() not in normalized_headers
    ]
    present_headers = [header for header in REQUIRED_SECURITY_HEADERS if header not in missing_headers]
    score = int((len(present_headers) / len(REQUIRED_SECURITY_HEADERS)) * 100)

    return {
        "score": score,
        "present_headers": present_headers,
        "missing_headers": missing_headers,
        "status": "pass" if not missing_headers else "needs_improvement",
    }
