import dataclasses
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

import yaml
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.alert import Alert
from app.models.log_event import LogEvent

GROUP_COLUMNS = {
    "source_ip": LogEvent.source_ip,
    "username": LogEvent.username,
    "hostname": LogEvent.hostname,
}


@dataclass(frozen=True)
class DetectionRule:
    id: str
    title: str
    description: str
    severity: str
    kind: str
    event_types: tuple[str, ...] = ()
    group_by: str = "hostname"
    threshold: int = 1
    window_seconds: int = 300
    cooldown_seconds: int = 300
    field: str = "raw_message"
    contains_any: tuple[str, ...] = dataclasses.field(default_factory=tuple)


def load_detection_rules() -> list[DetectionRule]:
    rules_path = Path(settings.detection_rules_path)
    if not rules_path.is_absolute():
        rules_path = Path.cwd() / rules_path
    if not rules_path.exists():
        raise RuntimeError(f"Detection rules file does not exist: {rules_path}")

    document = yaml.safe_load(rules_path.read_text(encoding="utf-8")) or {}
    raw_rules = document.get("rules", [])
    rules = []
    for raw in raw_rules:
        rules.append(
            DetectionRule(
                id=str(raw["id"]),
                title=str(raw["title"]),
                description=str(raw["description"]),
                severity=str(raw["severity"]),
                kind=str(raw["kind"]),
                event_types=tuple(str(value) for value in raw.get("event_types", [])),
                group_by=str(raw.get("group_by", "hostname")),
                threshold=int(raw.get("threshold", 1)),
                window_seconds=int(raw.get("window_seconds", 300)),
                cooldown_seconds=int(raw.get("cooldown_seconds", 300)),
                field=str(raw.get("field", "raw_message")),
                contains_any=tuple(str(value).lower() for value in raw.get("contains_any", [])),
            )
        )
    return rules


def evaluate_configured_rules(db: Session, events: list[LogEvent]) -> list[Alert]:
    alerts: list[Alert] = []
    fired_groups: set[tuple[str, str]] = set()
    now = datetime.utcnow()

    for rule in load_detection_rules():
        for event in events:
            group_value = str(getattr(event, rule.group_by, None) or "")
            if not group_value or not _rule_matches(db, rule, event, group_value, now):
                continue
            dedupe_key = (rule.id, group_value)
            if dedupe_key in fired_groups or _is_in_cooldown(db, rule, event, now):
                continue

            alert = Alert(
                rule_id=rule.id,
                machine_id=event.machine_id,
                title=rule.title,
                severity=rule.severity,
                source_ip=event.source_ip,
                description=f"{rule.description} Group: {group_value}.",
            )
            db.add(alert)
            alerts.append(alert)
            fired_groups.add(dedupe_key)

    if alerts:
        db.commit()
        for alert in alerts:
            db.refresh(alert)
    return alerts


def _rule_matches(
    db: Session,
    rule: DetectionRule,
    event: LogEvent,
    group_value: str,
    now: datetime,
) -> bool:
    if rule.kind == "event":
        return event.event_type in rule.event_types
    if rule.kind == "contains":
        value = str(getattr(event, rule.field, "") or "").lower()
        return any(pattern in value for pattern in rule.contains_any)
    if rule.kind != "threshold" or event.event_type not in rule.event_types:
        return False

    group_column = GROUP_COLUMNS.get(rule.group_by)
    if group_column is None:
        return False
    count = db.scalar(
        select(func.count(LogEvent.id)).where(
            LogEvent.occurred_at >= now - timedelta(seconds=rule.window_seconds),
            LogEvent.event_type.in_(rule.event_types),
            group_column == group_value,
        )
    )
    return int(count or 0) >= rule.threshold


def _is_in_cooldown(
    db: Session,
    rule: DetectionRule,
    event: LogEvent,
    now: datetime,
) -> bool:
    query = select(Alert.id).where(
        Alert.rule_id == rule.id,
        Alert.created_at >= now - timedelta(seconds=rule.cooldown_seconds),
    )
    if event.source_ip:
        query = query.where(Alert.source_ip == event.source_ip)
    elif event.machine_id:
        query = query.where(Alert.machine_id == event.machine_id)
    return db.scalar(query.limit(1)) is not None
