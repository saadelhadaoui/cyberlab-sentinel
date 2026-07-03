def score_linux_audit(passed_checks: int, total_checks: int) -> int:
    return int((passed_checks / total_checks) * 100) if total_checks else 0
