"""Sanity tests for the collector's extract_findings walker.

Imports the collector script directly so the check runs without installing
anything from the collector/ path.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path


def _load_collector_module():
    root = Path(__file__).resolve().parents[3]
    module_path = root / "collector" / "cyberlab_collector.py"
    spec = importlib.util.spec_from_file_location("cyberlab_collector", module_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COLLECTOR = _load_collector_module()


def test_extract_findings_generic_findings_key() -> None:
    report = {
        "findings": [
            {"id": "SECRET_AWS", "severity": "high", "message": "AWS key in .env"},
            {"id": "SECRET_JWT", "severity": "low", "message": "jwt-like string"},
        ]
    }
    result = COLLECTOR.extract_findings(report)
    assert len(result) == 2
    assert result[0]["severity"] == "high"
    assert result[1]["severity"] == "low"


def test_extract_findings_sarif_shape() -> None:
    report = {
        "runs": [
            {
                "results": [
                    {
                        "ruleId": "GO-SEC",
                        "level": "error",
                        "message": {"text": "os/exec injection"},
                    },
                    {"ruleId": "STYLE", "level": "note", "message": {"text": "cosmetic"}},
                ]
            }
        ]
    }
    result = COLLECTOR.extract_findings(report)
    assert [item["severity"] for item in result] == ["high", "low"]
    assert result[0]["title"] == "GO-SEC"


def test_extract_findings_top_level_list() -> None:
    report = [{"name": "docker_privileged", "severity": "critical", "description": "privileged"}]
    result = COLLECTOR.extract_findings(report)
    assert len(result) == 1
    assert result[0]["severity"] == "critical"


def test_extract_findings_unknown_shape_returns_empty() -> None:
    assert COLLECTOR.extract_findings({"summary": "nothing here"}) == []
    assert COLLECTOR.extract_findings("string") == []


def test_tool_event_types_cover_all_documented_tools() -> None:
    # Sanity: every tool this project documents must have an event_type mapping.
    documented = {
        "secrets",
        "dlp",
        "docker-audit",
        "sbom",
        "systemd-persistence",
        "credential-rotation",
        "credential-enum",
        "firewall-rules",
        "honeypot",
        "ebpf",
        "nta",
        "ja3-ja4",
        "ai-threat",
        "prompt-injection",
    }
    assert documented.issubset(set(COLLECTOR.TOOL_EVENT_TYPES))


if __name__ == "__main__":
    test_extract_findings_generic_findings_key()
    test_extract_findings_sarif_shape()
    test_extract_findings_top_level_list()
    test_extract_findings_unknown_shape_returns_empty()
    test_tool_event_types_cover_all_documented_tools()
    print("ok")
