def score_web_headers(present_count: int, total_count: int = 5) -> int:
    return int((present_count / total_count) * 100) if total_count else 0
