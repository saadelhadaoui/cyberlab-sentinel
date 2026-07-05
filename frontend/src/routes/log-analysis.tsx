import { createFileRoute } from "@tanstack/react-router";
import { useMutation } from "@tanstack/react-query";
import { useMemo } from "react";
import { useState } from "react";
import { AlertTriangle, Play, ShieldAlert } from "lucide-react";
import { PageHeader, Section, Btn } from "@/components/ui/page";
import { Badge, SeverityBadge } from "@/components/ui/badge-tone";
import { api, type LogAnalysisResponse } from "@/api/client";

export const Route = createFileRoute("/log-analysis")({
  head: () => ({
    meta: [
      { title: "SSH Log Analysis — CyberLab Sentinel" },
      {
        name: "description",
        content: "Analyze SSH auth logs to detect brute-force, suspicious IPs, and failed logins.",
      },
    ],
  }),
  component: LogAnalysisPage,
});

function LogAnalysisPage() {
  const [logs, setLogs] = useState("");
  const [result, setResult] = useState<LogAnalysisResponse | null>(null);
  const analysisMutation = useMutation({
    mutationFn: api.analyzeLogs,
    onSuccess: setResult,
  });

  const run = () => analysisMutation.mutate(logs);
  const failedEvents =
    result?.events.filter((event) => event.event_type === "failed_password") ?? [];
  const successfulEvents =
    result?.events.filter((event) => event.event_type === "accepted_login") ?? [];
  const sourceRows = useMemo(() => {
    if (!result) return [];
    const byIp = new Map<string, { failed: number; successful: number; users: Set<string> }>();
    for (const event of result.events) {
      const ip = event.source_ip ?? "local";
      const row = byIp.get(ip) ?? { failed: 0, successful: 0, users: new Set<string>() };
      if (event.event_type === "failed_password") row.failed += 1;
      if (event.event_type === "accepted_login") row.successful += 1;
      if (event.username) row.users.add(event.username);
      byIp.set(ip, row);
    }
    return Array.from(byIp.entries()).map(([ip, row]) => ({
      ip,
      ...row,
      verdict:
        result.alerts.find((alert) => alert.source_ip === ip)?.severity ??
        (row.failed >= 3 ? "medium" : "low"),
    }));
  }, [result]);

  return (
    <div>
      <PageHeader
        eyebrow="Analysis"
        title="SSH log analysis"
        description="Paste or upload SSH authentication logs to detect brute-force attempts, suspicious sources, and unusual login patterns."
      />

      <div className="container-page py-6 space-y-6">
        <Section title="Input" description="Supports /var/log/auth.log or journalctl output">
          <div className="p-4">
            <textarea
              value={logs}
              onChange={(e) => {
                setLogs(e.target.value);
                setResult(null);
                analysisMutation.reset();
              }}
              placeholder="Paste SSH log lines here…"
              className="w-full h-56 rounded-md border border-border bg-surface-muted p-3 font-mono text-xs text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring resize-y"
            />
            <div className="mt-3 flex items-center justify-between">
              <span className="text-xs text-muted-foreground">
                {logs.split("\n").filter(Boolean).length} lines
              </span>
              <Btn onClick={run} disabled={!logs.trim()}>
                <Play className="h-4 w-4" />{" "}
                {analysisMutation.isPending ? "Analyzing…" : "Run analysis"}
              </Btn>
            </div>
            {analysisMutation.isError && (
              <div className="mt-3 rounded-md border border-destructive/30 bg-destructive/5 px-3 py-2 text-xs text-destructive">
                Could not analyze logs. Make sure the backend is running on the configured API URL.
              </div>
            )}
          </div>
        </Section>

        {result && (
          <div className="space-y-6">
            <div className="grid gap-3 sm:grid-cols-4">
              <StatBox
                label="Total lines"
                value={String(logs.split("\n").filter(Boolean).length)}
              />
              <StatBox label="Parsed events" value={String(result.events.length)} />
              <StatBox label="Failed logins" value={String(failedEvents.length)} tone="warning" />
              <StatBox label="Successful logins" value={String(successfulEvents.length)} />
            </div>

            <Section title="Suspicious source IPs">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-surface-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                      <th className="px-4 py-2.5 font-medium">Source IP</th>
                      <th className="px-4 py-2.5 font-medium">Attempts</th>
                      <th className="px-4 py-2.5 font-medium">Users targeted</th>
                      <th className="px-4 py-2.5 font-medium">Verdict</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {sourceRows.map((row) => (
                      <tr key={row.ip}>
                        <td className="px-4 py-2.5 font-mono">{row.ip}</td>
                        <td className="px-4 py-2.5">
                          {row.failed} failed
                          {row.successful ? ` · ${row.successful} successful` : ""}
                        </td>
                        <td className="px-4 py-2.5 text-muted-foreground">
                          {Array.from(row.users).join(", ") || "unknown"}
                        </td>
                        <td className="px-4 py-2.5">
                          <Badge
                            tone={
                              row.verdict === "critical" || row.verdict === "high"
                                ? "danger"
                                : row.verdict === "medium"
                                  ? "warning"
                                  : "success"
                            }
                          >
                            {row.verdict === "high" || row.verdict === "critical"
                              ? "Suspicious"
                              : row.verdict === "medium"
                                ? "Review"
                                : "Normal"}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                    {sourceRows.length === 0 && (
                      <tr>
                        <td
                          colSpan={4}
                          className="px-4 py-8 text-center text-sm text-muted-foreground"
                        >
                          No source IPs were parsed from these logs.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </Section>

            <Section title="Findings & recommendations">
              <ul className="divide-y divide-border">
                {result.alerts.map((alert, index) => (
                  <Finding
                    key={`${alert.rule_id}-${index}`}
                    severity={
                      alert.severity === "critical" || alert.severity === "high"
                        ? "high"
                        : alert.severity === "medium"
                          ? "medium"
                          : "info"
                    }
                    title={alert.title}
                    detail={alert.description}
                    fix={
                      alert.rule_id === "SSH_BRUTE_FORCE"
                        ? "Block the source IP, enable rate limiting, and consider disabling password authentication."
                        : "Review the evidence and apply the relevant hardening recommendation."
                    }
                  />
                ))}
                {result.alerts.length === 0 && (
                  <li className="px-4 py-6 text-sm text-muted-foreground">
                    No security incidents were detected in the submitted logs.
                  </li>
                )}
              </ul>
            </Section>
          </div>
        )}

        {!result && (
          <div className="rounded-md border border-dashed border-border bg-surface-muted/40 px-6 py-10 text-center">
            <ShieldAlert className="mx-auto h-6 w-6 text-muted-foreground" />
            <p className="mt-2 text-sm text-muted-foreground">
              Paste log content above, then run analysis to see results here.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

function StatBox({ label, value, tone }: { label: string; value: string; tone?: "warning" }) {
  return (
    <div className="rounded-md border border-border bg-surface px-4 py-3">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div
        className={`mt-1 text-xl font-semibold ${tone === "warning" ? "text-warning" : "text-foreground"}`}
      >
        {value}
      </div>
    </div>
  );
}

function Finding({
  severity,
  title,
  detail,
  fix,
}: {
  severity: "high" | "medium" | "info";
  title: string;
  detail: string;
  fix: string;
}) {
  return (
    <li className="px-4 py-4">
      <div className="flex items-start gap-3">
        <AlertTriangle className="mt-0.5 h-4 w-4 text-muted-foreground shrink-0" />
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-1">
            <SeverityBadge severity={severity} />
            <h4 className="text-sm font-medium text-foreground">{title}</h4>
          </div>
          <p className="text-sm text-muted-foreground">{detail}</p>
          <p className="mt-2 text-sm">
            <span className="font-medium text-foreground">Fix: </span>
            <span className="text-muted-foreground">{fix}</span>
          </p>
        </div>
      </div>
    </li>
  );
}
