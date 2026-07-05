import { type ReactNode } from "react";

type Tone = "neutral" | "success" | "warning" | "danger" | "info" | "primary";

const toneClasses: Record<Tone, string> = {
  neutral: "bg-muted text-muted-foreground border-border",
  success:
    "bg-[color-mix(in_oklab,var(--color-success)_12%,transparent)] text-[color-mix(in_oklab,var(--color-success)_75%,black)] border-[color-mix(in_oklab,var(--color-success)_35%,transparent)]",
  warning:
    "bg-[color-mix(in_oklab,var(--color-warning)_18%,transparent)] text-[color-mix(in_oklab,var(--color-warning)_45%,black)] border-[color-mix(in_oklab,var(--color-warning)_45%,transparent)]",
  danger:
    "bg-[color-mix(in_oklab,var(--color-destructive)_10%,transparent)] text-[color-mix(in_oklab,var(--color-destructive)_75%,black)] border-[color-mix(in_oklab,var(--color-destructive)_35%,transparent)]",
  info: "bg-[color-mix(in_oklab,var(--color-info)_10%,transparent)] text-[color-mix(in_oklab,var(--color-info)_75%,black)] border-[color-mix(in_oklab,var(--color-info)_35%,transparent)]",
  primary:
    "bg-secondary text-secondary-foreground border-[color-mix(in_oklab,var(--color-primary)_25%,transparent)]",
};

export function Badge({
  children,
  tone = "neutral",
  className = "",
}: {
  children: ReactNode;
  tone?: Tone;
  className?: string;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${toneClasses[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

export function SeverityBadge({
  severity,
}: {
  severity: "critical" | "high" | "medium" | "low" | "info";
}) {
  const map = {
    critical: { tone: "danger" as const, label: "Critical" },
    high: { tone: "danger" as const, label: "High" },
    medium: { tone: "warning" as const, label: "Medium" },
    low: { tone: "info" as const, label: "Low" },
    info: { tone: "neutral" as const, label: "Info" },
  };
  const { tone, label } = map[severity];
  return <Badge tone={tone}>{label}</Badge>;
}

export function StatusDot({
  tone = "success",
}: {
  tone?: "success" | "warning" | "danger" | "neutral";
}) {
  const colorMap = {
    success: "bg-success",
    warning: "bg-warning",
    danger: "bg-destructive",
    neutral: "bg-muted-foreground",
  };
  return <span className={`inline-block h-2 w-2 rounded-full ${colorMap[tone]}`} />;
}
