def calculate_score(passed_checks: int, total_checks: int) -> int:
    if total_checks <= 0:
        return 0
    return int((passed_checks / total_checks) * 100)
