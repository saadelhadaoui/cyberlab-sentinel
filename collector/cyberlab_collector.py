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
            completed = process_actions(
                args.url,
                args.key,
                args.machine,
                args.execute_approved_actions,
            )
            save_state(args.state_file, state)
            print(
                f"events={accepted} cis_uploaded={cis_uploaded} actions_completed={completed}",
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
