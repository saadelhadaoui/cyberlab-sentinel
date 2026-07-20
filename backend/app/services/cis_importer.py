import json

from sqlalchemy.orm import Session

from app.models.linux_audit import LinuxAudit
from app.models.machine import Machine
from app.schemas.cis_schema import CisReportInput


def import_cis_report(db: Session, machine: Machine, report: CisReportInput) -> dict:
    score = round(report.summary.score_percent or 0)
    audit = LinuxAudit(
        machine_id=machine.id,
        score=score,
        findings=json.dumps(report.model_dump(mode="json", by_alias=True)),
        status="completed",
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)

    grouped_controls: dict[str, list[dict]] = {}
    for control in report.controls:
        status = control.status.lower()
        display_status = status if status in {"pass", "fail", "warn"} else "warn"
        grouped_controls.setdefault(control.section, []).append(
            {
                "id": control.id,
                "label": control.title,
                "status": display_status,
                "note": control.remediation or f"CIS status: {status}",
                "evidence": control.evidence or None,
            }
        )

    return {
        "id": audit.id,
        "machine": machine.hostname,
        "machine_id": machine.id,
        "score": score,
        "benchmark": report.cis_benchmark,
        "source": "cis_json",
        "groups": [
            {"title": section, "checks": checks} for section, checks in grouped_controls.items()
        ],
        "summary": {
            "checks": report.summary.total,
            "passed": report.summary.passed,
            "warnings": report.summary.warn + report.summary.skip,
            "failed": report.summary.fail,
        },
        "created_at": audit.created_at,
    }
