def run_linux_hardening_audit(machine_name: str) -> dict:
    return {
        "machine": machine_name,
        "score": 75,
        "findings": [
            "SSH password authentication should be reviewed",
            "Firewall status should be verified",
        ],
    }
