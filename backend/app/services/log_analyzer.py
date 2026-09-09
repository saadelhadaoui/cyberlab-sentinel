import re
from collections.abc import Iterable

SYSLOG_PATTERN = re.compile(
    # Accepts both classic RFC-3164 timestamps ("Sep  8 10:25:01")
    # and the modern ISO-8601 form used by systemd/rsyslog ("2026-09-08T10:25:01.070747-04:00").
    r"^(?P<timestamp>"
    r"[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}"
    r"|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?"
    r")\s+"
    r"(?P<host>\S+)\s+"
    r"(?P<process>[\w./-]+)(?:\[(?P<pid>\d+)\])?:\s*"
    r"(?P<message>.*)$"
)
IP_PATTERN = re.compile(r"from (?P<ip>(?:\d{1,3}\.){3}\d{1,3})")
INVALID_USER_PATTERN = re.compile(r"Invalid user (?P<username>[A-Za-z0-9_.-]+)")
FAILED_USER_PATTERN = re.compile(
    r"Failed password for (?:invalid user )?(?P<username>[A-Za-z0-9_.-]+)"
)
ACCEPTED_USER_PATTERN = re.compile(
    r"Accepted (?:password|publickey) for (?P<username>[A-Za-z0-9_.-]+)"
)
SUDO_USER_PATTERN = re.compile(r"sudo:\s+(?P<username>[A-Za-z0-9_.-]+)\s*:")
SUDO_SESSION_USER_PATTERN = re.compile(
    r"session opened for user \S+ by (?P<username>[A-Za-z0-9_.-]+)"
)
NEW_USER_PATTERN = re.compile(r"new user: name=(?P<username>[A-Za-z0-9_.-]+)")
COMMAND_PATTERN = re.compile(r"COMMAND=(?P<command>.+)$")

LOG_TAMPERING_PATTERNS = (
    "rm /var/log",
    "rm -rf /var/log",
    "truncate -s 0",
    "> /var/log",
    "journalctl --vacuum",
    "history -c",
    "unset HISTFILE",
)
REVERSE_SHELL_PATTERNS = (
    "/dev/tcp/",
    "bash -i",
    "sh -i",
    "nc -e",
    "ncat -e",
)


def _split_syslog_line(line: str) -> dict:
    match = SYSLOG_PATTERN.match(line)
    if not match:
        return {
            "timestamp": None,
            "host": None,
            "process": None,
            "pid": None,
            "message": line.strip(),
        }
    return match.groupdict()


def _detect_event_type(raw_line: str, message: str, process: str | None) -> str | None:
    tags = _detect_event_tags(raw_line, message, process)
    return tags[0] if tags else None


def _detect_event_tags(raw_line: str, message: str, process: str | None) -> list[str]:
    lower_raw = raw_line.lower()
    lower_message = message.lower()
    lower_process = (process or "").lower()
    tags = []

    if "invalid user" in lower_raw:
        tags.append("invalid_user")
    if "failed password" in lower_raw:
        tags.append("failed_password")
    if "accepted password" in lower_raw or "accepted publickey" in lower_raw:
        tags.append("accepted_login")
    if "useradd" in lower_process or "new user: name=" in lower_message:
        tags.append("user_created")
    if (
        "sudo" in lower_process
        or "sudo:" in lower_message
        or "pam_unix(sudo:session)" in lower_message
    ):
        tags.append("sudo_activity")
    if "cron" in lower_process or "crontab" in lower_message:
        tags.append("cron_activity")
    if any(pattern in lower_raw for pattern in REVERSE_SHELL_PATTERNS):
        tags.append("reverse_shell")
    if any(pattern in lower_raw for pattern in LOG_TAMPERING_PATTERNS):
        tags.append("log_tampering")
    return tags


def _extract_username(line: str) -> str | None:
    patterns = (
        INVALID_USER_PATTERN,
        FAILED_USER_PATTERN,
        ACCEPTED_USER_PATTERN,
        SUDO_USER_PATTERN,
        SUDO_SESSION_USER_PATTERN,
        NEW_USER_PATTERN,
    )
    for pattern in patterns:
        match = pattern.search(line)
        if match:
            return match.group("username")
    return None


def parse_auth_log_line(line: str) -> dict | None:
    parsed = _split_syslog_line(line)
    message = parsed["message"] or ""
    event_type = _detect_event_type(line, message, parsed["process"])
    if not event_type:
        return None

    ip_match = IP_PATTERN.search(line)
    command_match = COMMAND_PATTERN.search(line)

    return {
        "event_type": event_type,
        "tags": _detect_event_tags(line, message, parsed["process"]),
        "timestamp": parsed["timestamp"],
        "host": parsed["host"],
        "process": parsed["process"],
        "pid": parsed["pid"],
        "source_ip": ip_match.group("ip") if ip_match else None,
        "username": _extract_username(line),
        "command": command_match.group("command").strip() if command_match else None,
        "raw_message": line.strip(),
    }


def analyze_auth_log(content: str | Iterable[str]) -> list[dict]:
    lines = content.splitlines() if isinstance(content, str) else content
    events = []
    for line_number, line in enumerate(lines, start=1):
        event = parse_auth_log_line(line)
        if event:
            event["line_number"] = line_number
            events.append(event)
    return events
