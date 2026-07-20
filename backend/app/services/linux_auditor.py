import re
from typing import TypedDict


class AuditCheck(TypedDict):
    id: str
    label: str
    status: str
    note: str
    evidence: str | None


class AuditGroup(TypedDict):
    title: str
    checks: list[AuditCheck]


def _line_value(content: str, key: str) -> str | None:
    pattern = re.compile(rf"^\s*#?\s*{re.escape(key)}\s+(\S+)", re.IGNORECASE | re.MULTILINE)
    match = pattern.search(content)
    return match.group(1).lower() if match else None


def _contains(content: str, *patterns: str) -> bool:
    lower = content.lower()
    return any(pattern.lower() in lower for pattern in patterns)


def _check(
    id_: str,
    label: str,
    status: str,
    note: str,
    evidence: str | None = None,
) -> AuditCheck:
    return {
        "id": id_,
        "label": label,
        "status": status,
        "note": note,
        "evidence": evidence,
    }


def _ssh_checks(content: str) -> list[AuditCheck]:
    permit_root_login = _line_value(content, "PermitRootLogin")
    password_authentication = _line_value(content, "PasswordAuthentication")
    max_auth_tries = _line_value(content, "MaxAuthTries")

    checks = []
    if permit_root_login in {"no", "prohibit-password", "forced-commands-only"}:
        checks.append(
            _check(
                "ssh_root_login",
                "Root login over SSH is restricted",
                "pass",
                f"PermitRootLogin is {permit_root_login}.",
                f"PermitRootLogin {permit_root_login}",
            )
        )
    elif permit_root_login:
        checks.append(
            _check(
                "ssh_root_login",
                "Root login over SSH is restricted",
                "fail",
                f"PermitRootLogin is {permit_root_login}.",
                f"PermitRootLogin {permit_root_login}",
            )
        )
    else:
        checks.append(
            _check(
                "ssh_root_login",
                "Root login over SSH is restricted",
                "warn",
                "PermitRootLogin was not found in the submitted evidence.",
            )
        )

    if password_authentication == "no":
        checks.append(
            _check(
                "ssh_password_authentication",
                "Password authentication is disabled",
                "pass",
                "PasswordAuthentication is disabled.",
                "PasswordAuthentication no",
            )
        )
    elif password_authentication:
        checks.append(
            _check(
                "ssh_password_authentication",
                "Password authentication is disabled",
                "warn",
                f"PasswordAuthentication is {password_authentication}.",
                f"PasswordAuthentication {password_authentication}",
            )
        )
    else:
        checks.append(
            _check(
                "ssh_password_authentication",
                "Password authentication is disabled",
                "warn",
                "PasswordAuthentication was not found in the submitted evidence.",
            )
        )

    if max_auth_tries and max_auth_tries.isdigit():
        tries = int(max_auth_tries)
        checks.append(
            _check(
                "ssh_max_auth_tries",
                "MaxAuthTries is 4 or less",
                "pass" if tries <= 4 else "warn",
                f"MaxAuthTries is {tries}.",
                f"MaxAuthTries {tries}",
            )
        )
    else:
        checks.append(
            _check(
                "ssh_max_auth_tries",
                "MaxAuthTries is 4 or less",
                "warn",
                "MaxAuthTries was not found in the submitted evidence.",
            )
        )

    return checks


def _firewall_checks(content: str) -> list[AuditCheck]:
    if _contains(content, "status: active", "ufw active", "firewalld is running"):
        return [
            _check(
                "firewall_active",
                "Host firewall is active",
                "pass",
                "Firewall output indicates an active firewall.",
            )
        ]
    if _contains(content, "status: inactive", "ufw inactive", "firewalld is not running"):
        return [
            _check(
                "firewall_active",
                "Host firewall is active",
                "fail",
                "Firewall output indicates the firewall is inactive.",
            )
        ]
    return [
        _check(
            "firewall_active",
            "Host firewall is active",
            "warn",
            "No firewall status output was found in the submitted evidence.",
        )
    ]


def _permission_checks(content: str) -> list[AuditCheck]:
    sudoers_secure = re.search(r"(?m)(?:^|\s)(?:-|0)?440\s+.*?/etc/sudoers\b", content)
    sudoers_insecure = re.search(
        r"(?m)(?:^|\s)(?:-|0)?(?:644|666|777)\s+.*?/etc/sudoers\b", content
    )
    shadow_secure = re.search(r"(?m)(?:^|\s)(?:-|0)?(?:400|600|640)\s+.*?/etc/shadow\b", content)
    shadow_insecure = re.search(r"(?m)(?:^|\s)(?:-|0)?(?:644|666|777)\s+.*?/etc/shadow\b", content)

    return [
        _check(
            "sudoers_permissions",
            "/etc/sudoers permissions are restrictive",
            "pass" if sudoers_secure else "fail" if sudoers_insecure else "warn",
            "Submitted permissions show /etc/sudoers is protected."
            if sudoers_secure
            else "Submitted permissions show /etc/sudoers is too permissive."
            if sudoers_insecure
            else "/etc/sudoers permissions were not found in the submitted evidence.",
            sudoers_secure.group(0).strip()
            if sudoers_secure
            else sudoers_insecure.group(0).strip()
            if sudoers_insecure
            else None,
        ),
        _check(
            "shadow_permissions",
            "/etc/shadow permissions are restrictive",
            "pass" if shadow_secure else "fail" if shadow_insecure else "warn",
            "Submitted permissions show /etc/shadow is protected."
            if shadow_secure
            else "Submitted permissions show /etc/shadow is too permissive."
            if shadow_insecure
            else "/etc/shadow permissions were not found in the submitted evidence.",
            shadow_secure.group(0).strip()
            if shadow_secure
            else shadow_insecure.group(0).strip()
            if shadow_insecure
            else None,
        ),
    ]


def _update_checks(content: str) -> list[AuditCheck]:
    if _contains(content, "0 upgraded, 0 newly installed", "no packages can be upgraded"):
        return [
            _check(
                "package_updates",
                "No pending package updates were reported",
                "pass",
                "Package manager output reports no pending upgrades.",
            )
        ]
    if re.search(r"\b\d+\s+(?:packages?\s+)?(?:can be upgraded|upgraded)", content, re.IGNORECASE):
        return [
            _check(
                "package_updates",
                "No pending package updates were reported",
                "warn",
                "Package manager output reports pending upgrades.",
            )
        ]
    return [
        _check(
            "package_updates",
            "No pending package updates were reported",
            "warn",
            "No package update output was found in the submitted evidence.",
        )
    ]


def _score(checks: list[AuditCheck]) -> int:
    if not checks:
        return 0
    weight = {"pass": 1.0, "warn": 0.5, "fail": 0.0}
    return int((sum(weight.get(check["status"], 0.0) for check in checks) / len(checks)) * 100)


def run_linux_hardening_audit(machine_name: str, evidence: str) -> dict:
    groups: list[AuditGroup] = [
        {"title": "SSH configuration", "checks": _ssh_checks(evidence)},
        {"title": "Firewall", "checks": _firewall_checks(evidence)},
        {"title": "File permissions", "checks": _permission_checks(evidence)},
        {"title": "Updates", "checks": _update_checks(evidence)},
    ]
    checks = [check for group in groups for check in group["checks"]]
    return {
        "machine": machine_name,
        "score": _score(checks),
        "groups": groups,
        "summary": {
            "checks": len(checks),
            "passed": sum(1 for check in checks if check["status"] == "pass"),
            "warnings": sum(1 for check in checks if check["status"] == "warn"),
            "failed": sum(1 for check in checks if check["status"] == "fail"),
        },
    }
