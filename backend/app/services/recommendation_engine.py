def recommend_for_ssh_bruteforce(source_ip: str, attempts: int) -> list[dict]:
    if attempts <= 5:
        return []

    return [
        {
            "category": "ssh",
            "priority": "high",
            "title": "Reduce SSH brute-force exposure",
            "description": (
                f"IP {source_ip} generated {attempts} failed attempts. Review access logs, "
                "enforce strong authentication, enable rate limiting, and consider blocking the source."
            ),
        }
    ]


def recommend_for_missing_headers(missing_headers: list[str]) -> list[dict]:
    recommendations = []
    for header in missing_headers:
        recommendations.append(
            {
                "category": "web",
                "priority": "medium",
                "title": f"Add {header}",
                "description": f"Configure the {header} HTTP security header on the audited web service.",
            }
        )
    return recommendations
