import re
from collections.abc import Iterable

IP_PATTERN = re.compile(r"from (?P<ip>(?:\d{1,3}\.){3}\d{1,3})")
INVALID_USER_PATTERN = re.compile(r"Invalid user (?P<username>[A-Za-z0-9_.-]+)")
FAILED_USER_PATTERN = re.compile(r"Failed password for (?:invalid user )?(?P<username>[A-Za-z0-9_.-]+)")


def parse_auth_log_line(line: str) -> dict | None:
    event_type = None
    if "Invalid user" in line:
        event_type = "invalid_user"
    if "Failed password" in line:
        event_type = "failed_password"

    if not event_type:
        return None

    ip_match = IP_PATTERN.search(line)
    invalid_user_match = INVALID_USER_PATTERN.search(line)
    failed_user_match = FAILED_USER_PATTERN.search(line)

    return {
        "event_type": event_type,
        "source_ip": ip_match.group("ip") if ip_match else None,
        "username": (
            invalid_user_match.group("username")
            if invalid_user_match
            else failed_user_match.group("username")
            if failed_user_match
            else None
        ),
        "raw_message": line.strip(),
    }


def analyze_auth_log(content: str | Iterable[str]) -> list[dict]:
    lines = content.splitlines() if isinstance(content, str) else content
    events = []
    for line in lines:
        event = parse_auth_log_line(line)
        if event:
            events.append(event)
    return events
