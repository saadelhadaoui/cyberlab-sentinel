def summarize_security_context(context: str) -> str:
    lines = [line.strip() for line in context.splitlines() if line.strip()]
    if not lines:
        return "No security context was provided."

    preview = " ".join(lines[:3])
    suffix = "" if len(lines) <= 3 else f" {len(lines) - 3} additional line(s) omitted."
    return f"Security context summary: {preview[:500]}{suffix}"
