from collections import defaultdict
from typing import Any

SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}
REVERSE_SHELL_PATTERNS = (
    "/dev/tcp/",
    "bash -i",
    "sh -i",
    "nc -e",
    "ncat -e",
)
LOG_TAMPERING_PATTERNS = (
    "rm /var/log",
    "rm -rf /var/log",
    "truncate -s 0",
    "> /var/log",
    "journalctl --vacuum",
    "history -c",
    "unset HISTFILE",
)


def _alert(
    *,
    rule_id: str,
    title: str,
    severity: str,
    description: str,
    source_ip: str | None = None,
    username: str | None = None,
    tactic: str | None = None,
    technique_id: str | None = None,
    confidence: str = "medium",
    evidence: list[str] | None = None,
    event_count: int | None = None,
) -> dict:
    alert: dict[str, Any] = {
        "rule_id": rule_id,
        "title": title,
        "severity": severity,
        "source_ip": source_ip,
        "username": username,
        "description": description,
        "tactic": tactic,
        "technique_id": technique_id,
        "confidence": confidence,
        "evidence": evidence or [],
    }
    if event_count is not None:
        alert["event_count"] = event_count
    return alert


def _raw_messages(events: list[dict], limit: int = 5) -> list[str]:
    return [event.get("raw_message", "") for event in events[:limit] if event.get("raw_message")]


def _has_signal(event: dict, signal: str) -> bool:
    return event.get("event_type") == signal or signal in event.get("tags", [])


def detect_bruteforce(events: list[dict], threshold: int = 5) -> list[dict]:
    failed_by_ip: dict[str, list[dict]] = defaultdict(list)
    for event in events:
        if _has_signal(event, "failed_password") and event.get("source_ip"):
            failed_by_ip[event["source_ip"]].append(event)

    alerts = []
    for source_ip, source_events in failed_by_ip.items():
        count = len(source_events)
        if count > threshold:
            alert = _alert(
                rule_id="SSH_BRUTE_FORCE",
                title="Possible SSH brute-force activity",
                severity="high",
                source_ip=source_ip,
                description=f"{count} failed SSH password attempts detected from {source_ip}.",
                tactic="Credential Access",
                technique_id="T1110",
                confidence="high" if count >= threshold * 2 else "medium",
                evidence=_raw_messages(source_events),
                event_count=count,
            )
            alert["attempts"] = count
            alerts.append(alert)
    return alerts


def detect_security_incidents(events: list[dict], brute_force_threshold: int = 5) -> list[dict]:
    alerts = detect_bruteforce(events, threshold=brute_force_threshold)
    alerts.extend(_detect_invalid_user_spray(events))
    alerts.extend(_detect_success_after_bruteforce(events, threshold=brute_force_threshold))
    alerts.extend(_detect_sudo_activity(events))
    alerts.extend(_detect_user_creation(events))
    alerts.extend(_detect_reverse_shell(events))
    alerts.extend(_detect_log_tampering(events))
    alerts.extend(_detect_cron_persistence(events))
    alerts.extend(_detect_multi_stage_attack(alerts))
    return _dedupe_alerts(alerts)


def _detect_invalid_user_spray(events: list[dict], threshold: int = 3) -> list[dict]:
    invalid_by_ip: dict[str, list[dict]] = defaultdict(list)
    for event in events:
        if _has_signal(event, "invalid_user") and event.get("source_ip"):
            invalid_by_ip[event["source_ip"]].append(event)

    alerts = []
    for source_ip, source_events in invalid_by_ip.items():
        usernames = sorted(
            {str(event["username"]) for event in source_events if event.get("username")}
        )
        if len(source_events) >= threshold and len(usernames) >= threshold:
            alerts.append(
                _alert(
                    rule_id="SSH_USER_ENUMERATION",
                    title="Possible SSH username enumeration",
                    severity="medium",
                    source_ip=source_ip,
                    description=(
                        f"{len(source_events)} invalid SSH usernames were attempted from {source_ip}: "
                        f"{', '.join(usernames[:5])}."
                    ),
                    tactic="Credential Access",
                    technique_id="T1110.001",
                    confidence="medium",
                    evidence=_raw_messages(source_events),
                    event_count=len(source_events),
                )
            )
    return alerts


def _detect_success_after_bruteforce(events: list[dict], threshold: int) -> list[dict]:
    failures = [
        event
        for event in events
        if _has_signal(event, "failed_password") and event.get("source_ip")
    ]
    successful_logins = [
        event for event in events if _has_signal(event, "accepted_login") and event.get("source_ip")
    ]

    alerts = []
    for event in successful_logins:
        source_ip = event["source_ip"]
        failed_count = sum(
            1
            for failure in failures
            if failure.get("source_ip") == source_ip and _is_before(failure, event)
        )
        if failed_count > threshold:
            alerts.append(
                _alert(
                    rule_id="SSH_BRUTE_FORCE_SUCCESS",
                    title="Successful SSH login after repeated failures",
                    severity="critical",
                    source_ip=source_ip,
                    username=event.get("username"),
                    description=(
                        f"SSH login for {event.get('username') or 'an account'} succeeded from "
                        f"{source_ip} after {failed_count} failed attempts."
                    ),
                    tactic="Initial Access",
                    technique_id="T1078",
                    confidence="high",
                    evidence=[event.get("raw_message", "")],
                    event_count=failed_count + 1,
                )
            )
    return alerts


def _is_before(candidate: dict, reference: dict) -> bool:
    candidate_line = candidate.get("line_number")
    reference_line = reference.get("line_number")
    if candidate_line is not None and reference_line is not None:
        return int(candidate_line) < int(reference_line)
    return True


def _detect_sudo_activity(events: list[dict], threshold: int = 3) -> list[dict]:
    sudo_events = [event for event in events if _has_signal(event, "sudo_activity")]
    if not sudo_events:
        return []

    by_user: dict[str, list[dict]] = defaultdict(list)
    for event in sudo_events:
        by_user[event.get("username") or "unknown"].append(event)

    alerts = []
    for username, user_events in by_user.items():
        severity = "high" if len(user_events) >= threshold else "medium"
        alerts.append(
            _alert(
                rule_id="SUDO_PRIVILEGE_ESCALATION",
                title="Suspicious sudo privilege activity",
                severity=severity,
                username=None if username == "unknown" else username,
                description=f"{len(user_events)} sudo event(s) detected for {username}.",
                tactic="Privilege Escalation",
                technique_id="T1548",
                confidence="high" if len(user_events) >= threshold else "medium",
                evidence=_raw_messages(user_events),
                event_count=len(user_events),
            )
        )
    return alerts


def _detect_user_creation(events: list[dict]) -> list[dict]:
    alerts = []
    for event in events:
        if _has_signal(event, "user_created"):
            username = event.get("username")
            alerts.append(
                _alert(
                    rule_id="NEW_USER_CREATION",
                    title="New system user account created",
                    severity="high",
                    username=username,
                    description=f"New local account created: {username or 'unknown user'}.",
                    tactic="Persistence",
                    technique_id="T1136",
                    confidence="high",
                    evidence=[event.get("raw_message", "")],
                    event_count=1,
                )
            )
    return alerts


def _detect_reverse_shell(events: list[dict]) -> list[dict]:
    alerts = []
    for event in events:
        raw_message = event.get("raw_message", "").lower()
        if _has_signal(event, "reverse_shell") or any(
            pattern in raw_message for pattern in REVERSE_SHELL_PATTERNS
        ):
            alerts.append(
                _alert(
                    rule_id="REVERSE_SHELL",
                    title="Possible reverse shell execution",
                    severity="critical",
                    username=event.get("username"),
                    description="A command pattern commonly used for reverse shells was observed.",
                    tactic="Execution",
                    technique_id="T1059",
                    confidence="high",
                    evidence=[event.get("raw_message", "")],
                    event_count=1,
                )
            )
    return alerts


def _detect_log_tampering(events: list[dict]) -> list[dict]:
    alerts = []
    for event in events:
        raw_message = event.get("raw_message", "").lower()
        if _has_signal(event, "log_tampering") or any(
            pattern in raw_message for pattern in LOG_TAMPERING_PATTERNS
        ):
            alerts.append(
                _alert(
                    rule_id="LOG_TAMPERING",
                    title="Possible log tampering",
                    severity="high",
                    username=event.get("username"),
                    description="A command pattern consistent with log cleanup or evidence removal was observed.",
                    tactic="Defense Evasion",
                    technique_id="T1070",
                    confidence="high",
                    evidence=[event.get("raw_message", "")],
                    event_count=1,
                )
            )
    return alerts


def _detect_cron_persistence(events: list[dict]) -> list[dict]:
    suspicious_cron = [
        event
        for event in events
        if _has_signal(event, "cron_activity")
        and _looks_like_persistence(event.get("raw_message", ""))
    ]
    if not suspicious_cron:
        return []

    return [
        _alert(
            rule_id="CRON_PERSISTENCE",
            title="Suspicious cron persistence",
            severity="medium",
            description="Cron activity contains command patterns commonly used for persistence.",
            tactic="Persistence",
            technique_id="T1053",
            confidence="medium",
            evidence=_raw_messages(suspicious_cron),
            event_count=len(suspicious_cron),
        )
    ]


def _detect_multi_stage_attack(alerts: list[dict]) -> list[dict]:
    tactics = [str(alert["tactic"]) for alert in alerts if alert.get("tactic")]
    unique_tactics: list[str] = []
    for tactic in tactics:
        if tactic not in unique_tactics:
            unique_tactics.append(tactic)

    if len(unique_tactics) < 3:
        return []

    severity = "critical" if len(unique_tactics) >= 4 else "high"
    return [
        _alert(
            rule_id="MULTI_STAGE_ATTACK",
            title="Correlated multi-stage Linux attack",
            severity=severity,
            description="Multiple attacker tactics were observed in the same log analysis window.",
            tactic="Multi-Stage Attack",
            technique_id="TA0001+TA0002+TA0003",
            confidence="high" if severity == "critical" else "medium",
            evidence=[f"Observed tactics: {', '.join(unique_tactics)}"],
            event_count=len(alerts),
        )
    ]


def _looks_like_persistence(raw_message: str) -> bool:
    lower = raw_message.lower()
    return any(
        pattern in lower
        for pattern in (
            "@reboot",
            "curl ",
            "wget ",
            "/dev/tcp/",
            "nc ",
            "ncat ",
            "chmod +x",
            "bash -c",
        )
    )


def _dedupe_alerts(alerts: list[dict]) -> list[dict]:
    deduped: dict[tuple[object, ...], dict] = {}
    for alert in alerts:
        key = (
            alert.get("rule_id"),
            alert.get("source_ip"),
            alert.get("username"),
            tuple(alert.get("evidence", [])[:1]),
        )
        existing = deduped.get(key)
        if not existing or SEVERITY_RANK[alert["severity"]] > SEVERITY_RANK[existing["severity"]]:
            deduped[key] = alert
    return list(deduped.values())
