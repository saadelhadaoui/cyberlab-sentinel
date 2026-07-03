from collections import Counter


def detect_bruteforce(events: list[dict], threshold: int = 5) -> list[dict]:
    failed_attempts = Counter(
        event.get("source_ip")
        for event in events
        if event.get("event_type") == "failed_password" and event.get("source_ip")
    )

    alerts = []
    for source_ip, count in failed_attempts.items():
        if count > threshold:
            alerts.append(
                {
                    "title": "Possible SSH brute-force activity",
                    "severity": "high",
                    "source_ip": source_ip,
                    "attempts": count,
                    "description": f"{count} failed SSH password attempts detected from {source_ip}.",
                }
            )
    return alerts
