#!/usr/bin/env python3
"""Minimal CyberLab Sentinel collector for authorized Linux lab machines."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def request_json(
    base_url: str,
    collector_key: str,
    path: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}{path}",
        data=body,
        method=method,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Collector-Key": collector_key,
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode())


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temporary.replace(path)


def read_new_lines(path: Path, state: dict[str, Any], from_start: bool) -> list[str]:
    if not path.exists():
        return []
    size = path.stat().st_size
    offset = int(state.get("log_offset", 0))
    if "log_offset" not in state and not from_start:
        offset = size
    if offset > size:
        offset = 0
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        handle.seek(offset)
        lines = [line.rstrip("\n") for line in handle if line.strip()]
        state["log_offset"] = handle.tell()
    return lines


def send_auth_events(
    base_url: str,
    collector_key: str,
    machine: str,
    lines: list[str],
) -> int:
    accepted = 0
    for start in range(0, len(lines), 200):
        batch = lines[start : start + 200]
        response = request_json(
            base_url,
            collector_key,
            "/api/v1/events/ingest",
            method="POST",
            payload={
                "machine": machine,
                "events": [
                    {
                        "source_type": "auth",
                        "hostname": machine,
                        "raw_message": line,
                    }
                    for line in batch
                ],
            },
        )
        accepted += int(response.get("accepted", 0))
    return accepted


def send_heartbeat(base_url: str, collector_key: str, machine: str) -> None:
    request_json(
        base_url,
        collector_key,
        f"/api/v1/machines/collector/{machine}/heartbeat",
        method="POST",
    )


def upload_cis_report(
    base_url: str,
    collector_key: str,
    report_path: Path,
    state: dict[str, Any],
) -> bool:
    if not report_path.exists():
        return False
    modified = report_path.stat().st_mtime_ns
    if state.get("cis_report_mtime") == modified:
        return False
    report = json.loads(report_path.read_text(encoding="utf-8"))
    request_json(
        base_url,
        collector_key,
        "/api/v1/linux-audits/collector-import",
        method="POST",
        payload=report,
    )
    state["cis_report_mtime"] = modified
    return True


# Maps the short --tool-report name to the event_type used by detection_rules.yml.
# Add entries here when wiring a new external scanner; nothing else changes.
TOOL_EVENT_TYPES: dict[str, str] = {
    "secrets": "secret_found",
    "dlp": "dlp_match",
    "docker-audit": "docker_finding",
    "sbom": "sbom_vuln",
    "systemd-persistence": "systemd_persistence",
    "credential-rotation": "credential_stale",
    "credential-enum": "credential_exposure",
    "firewall-rules": "firewall_finding",
    "honeypot": "honeypot_hit",
    "ebpf": "ebpf_alert",
    "nta": "nta_anomaly",
    "ja3-ja4": "tls_fingerprint",
    "ai-threat": "ai_threat",
    "prompt-injection": "prompt_injection",
}
_SEVERITY_ALIASES = {
    "error": "high",
    "err": "high",
    "warning": "medium",
    "warn": "medium",
    "note": "low",
    "informational": "info",
    "moderate": "medium",
}


def _normalize_severity(value: Any) -> str:
    text = str(value or "medium").lower().strip()
    text = _SEVERITY_ALIASES.get(text, text)
    return text if text in {"info", "low", "medium", "high", "critical"} else "medium"


def _normalize_finding(item: Any) -> dict[str, Any]:
    if not isinstance(item, dict):
        return {"title": "finding", "severity": "medium", "message": str(item)[:2000], "data": {"value": item}}
    severity = _normalize_severity(item.get("severity") or item.get("level") or item.get("risk"))
    title = (
        item.get("title")
        or item.get("rule_id")
        or item.get("id")
        or item.get("name")
        or item.get("check")
        or "finding"
    )
    message = (
        item.get("message")
        or item.get("description")
        or item.get("summary")
        or item.get("remediation")
        or json.dumps(item, default=str)[:2000]
    )
    return {"title": str(title)[:200], "severity": severity, "message": str(message)[:2000], "data": item}


def extract_findings(report: Any) -> list[dict[str, Any]]:
    """Walk common JSON scanner-output shapes and return a flat list of findings."""
    if isinstance(report, list):
        return [_normalize_finding(item) for item in report]
    if not isinstance(report, dict):
        return []
    if isinstance(report.get("runs"), list):  # SARIF
        findings = []
        for run in report["runs"]:
            for result in run.get("results", []) or []:
                findings.append(
                    _normalize_finding(
                        {
                            "id": result.get("ruleId"),
                            "severity": result.get("level", "warning"),
                            "message": (result.get("message") or {}).get("text") or result.get("ruleId"),
                            "raw": result,
                        }
                    )
                )
        return findings
    for key in ("findings", "results", "issues", "vulnerabilities", "hits", "matches", "alerts", "detections"):
        value = report.get(key)
        if isinstance(value, list):
            return [_normalize_finding(item) for item in value]
    return []


def upload_tool_report(
    base_url: str,
    collector_key: str,
    machine: str,
    tool_name: str,
    report_path: Path,
    state: dict[str, Any],
) -> int:
    event_type = TOOL_EVENT_TYPES.get(tool_name)
    if not event_type:
        print(f"unknown --tool-report name: {tool_name}", file=sys.stderr)
        return 0
    if not report_path.exists():
        return 0
    modified = report_path.stat().st_mtime_ns
    state_key = f"tool_report_{tool_name}_mtime"
    if state.get(state_key) == modified:
        return 0
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return 0

    findings = [f for f in extract_findings(report) if f["severity"] in {"medium", "high", "critical"}]
    state[state_key] = modified
    if not findings:
        return 0

    events = [
        {
            "source_type": tool_name,
            "event_type": event_type,
            "severity": finding["severity"],
            "hostname": machine,
            "raw_message": f"[{tool_name}] {finding['title']}: {finding['message']}"[:20000],
            "data": {"finding": finding["data"]},
        }
        for finding in findings
    ]
    accepted = 0
    for start in range(0, len(events), 200):
        response = request_json(
            base_url,
            collector_key,
            "/api/v1/events/ingest",
            method="POST",
            payload={"machine": machine, "events": events[start : start + 200]},
        )
        accepted += int(response.get("accepted", 0))
    return accepted


def process_actions(
    base_url: str,
    collector_key: str,
    machine: str,
    execute: bool,
) -> int:
    response = request_json(
        base_url,
        collector_key,
        f"/api/v1/response-actions/collector/{machine}",
    )
    if not response.get("enabled") or not execute:
        return 0

    completed = 0
    for action in response.get("items", []):
        success, result = execute_action(action)
        request_json(
            base_url,
            collector_key,
            f"/api/v1/response-actions/{action['id']}/complete",
            method="POST",
            payload={"success": success, "result": result},
        )
        completed += 1
    return completed


def execute_action(action: dict[str, Any]) -> tuple[bool, str]:
    if action.get("action_type") != "block_ip":
        return False, "Collector rejected an unsupported action type"
    ufw = shutil.which("ufw")
    if not ufw:
        return False, "ufw is not installed on this machine"
    command = [ufw, "deny", "from", str(action["target"])]
    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    output = (completed.stdout + completed.stderr).strip()
    return completed.returncode == 0, output or f"ufw exited with {completed.returncode}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=os.getenv("SENTINEL_URL"))
    parser.add_argument("--key", default=os.getenv("SENTINEL_COLLECTOR_KEY"))
    parser.add_argument("--machine", default=os.getenv("SENTINEL_MACHINE", socket.gethostname()))
    parser.add_argument(
        "--auth-log",
        type=Path,
        default=Path(os.getenv("SENTINEL_AUTH_LOG", "/var/log/auth.log")),
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=Path(os.getenv("SENTINEL_STATE_FILE", "/var/lib/cyberlab-sentinel/state.json")),
    )
    parser.add_argument("--cis-report", type=Path)
    parser.add_argument(
        "--tool-report",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help=(
            "Ingest JSON output from an external scanner. Repeatable. "
            f"Known NAMEs: {', '.join(sorted(TOOL_EVENT_TYPES))}."
        ),
    )
    parser.add_argument("--interval", type=float, default=10)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--from-start", action="store_true")
    parser.add_argument(
        "--execute-approved-actions",
        action="store_true",
        help="Execute administrator-approved block_ip actions with ufw",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.url or not args.key:
        print("SENTINEL_URL and SENTINEL_COLLECTOR_KEY are required", file=sys.stderr)
        return 2

    state = load_state(args.state_file)
    while True:
        try:
            send_heartbeat(args.url, args.key, args.machine)
            lines = read_new_lines(args.auth_log, state, args.from_start)
            accepted = send_auth_events(args.url, args.key, args.machine, lines) if lines else 0
            cis_uploaded = (
                upload_cis_report(args.url, args.key, args.cis_report, state)
                if args.cis_report
                else False
            )
            tool_events = 0
            for spec in args.tool_report:
                name, sep, path = spec.partition("=")
                if not sep:
                    print(f"invalid --tool-report spec (expected NAME=PATH): {spec}", file=sys.stderr)
                    continue
                tool_events += upload_tool_report(
                    args.url, args.key, args.machine, name.strip(), Path(path.strip()), state
                )
            completed = process_actions(
                args.url,
                args.key,
                args.machine,
                args.execute_approved_actions,
            )
            save_state(args.state_file, state)
            print(
                f"events={accepted} cis_uploaded={cis_uploaded} "
                f"tool_events={tool_events} actions_completed={completed}",
                flush=True,
            )
        except (OSError, ValueError, urllib.error.URLError) as exc:
            print(f"collector error: {exc}", file=sys.stderr, flush=True)
            if args.once:
                return 1
        if args.once:
            return 0
        time.sleep(max(args.interval, 1))


if __name__ == "__main__":
    raise SystemExit(main())
