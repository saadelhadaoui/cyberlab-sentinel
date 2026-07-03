SEVERITY_WEIGHTS = {"low": 1, "medium": 2, "high": 3, "critical": 4}


def severity_weight(severity: str) -> int:
    return SEVERITY_WEIGHTS.get(severity.lower(), 0)
