from app.services.log_analyzer import analyze_auth_log


def parse_auth_log(content: str) -> list[dict]:
    return analyze_auth_log(content)
