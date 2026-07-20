import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { CheckCircle2, XCircle, MinusCircle, Play, HardDrive } from "lucide-react";
import { PageHeader, Section, Btn } from "@/components/ui/page";
import { Badge } from "@/components/ui/badge-tone";
import { api, type LinuxAuditResponse } from "@/api/client";

export const Route = createFileRoute("/linux-audit")({
  head: () => ({
    meta: [
      { title: "Linux Audit — CyberLab Sentinel" },
      {
        name: "description",
        content: "Linux hardening checks across SSH, users, firewall, permissions, and updates.",
      },
    ],
  }),
  component: LinuxAuditPage,
});

type Check = LinuxAuditResponse["groups"][number]["checks"][number];

function icon(s: Check["status"]) {
  if (s === "pass") return <CheckCircle2 className="h-4 w-4 text-success" />;
  if (s === "fail") return <XCircle className="h-4 w-4 text-destructive" />;
  return <MinusCircle className="h-4 w-4 text-warning" />;
}
function badge(s: Check["status"]) {
  if (s === "pass") return <Badge tone="success">Pass</Badge>;
  if (s === "fail") return <Badge tone="danger">Fail</Badge>;
  return <Badge tone="warning">Warn</Badge>;
}

function LinuxAuditPage() {
  const [machine, setMachine] = useState("");
  const [evidence, setEvidence] = useState("");
  const [cisJson, setCisJson] = useState("");
  const [result, setResult] = useState<LinuxAuditResponse | null>(null);
  const auditStatusQuery = useQuery({
    queryKey: ["linux-audit-status"],
    queryFn: api.linuxAuditStatus,
  });
  const auditMutation = useMutation({
    mutationFn: () => api.analyzeLinuxEvidence(machine, evidence),
    onSuccess: setResult,
  });
  const cisImportMutation = useMutation({
    mutationFn: (content: string) =>
      api.importCisReport(JSON.parse(content) as Record<string, unknown>),
    onSuccess: setResult,
  });
  const summary = result?.summary;

  return (
    <div>
      <PageHeader
        eyebrow="Compliance"
        title="Linux hardening audit"
        description="Analyze submitted Linux configuration and command output. Results are based on the evidence you provide."
        actions={
          <Btn
            onClick={() => auditMutation.mutate()}
            disabled={auditMutation.isPending || !machine.trim() || !evidence.trim()}
          >
            <Play className="h-4 w-4" /> {auditMutation.isPending ? "Analyzing…" : "Run audit"}
          </Btn>
        }
      />

      <div className="container-page py-6 space-y-6">
        <Section title="Target">
          <div className="p-4 space-y-3 text-sm">
            <div className="flex flex-wrap items-center gap-3">
              <HardDrive className="h-4 w-4 text-muted-foreground" />
              <input
                value={machine}
                onChange={(e) => {
                  setMachine(e.target.value);
                  setResult(null);
                  auditMutation.reset();
                }}
                placeholder="hostname or IP"
                className="h-9 min-w-[220px] rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring"
              />
              <span className="text-muted-foreground">
                {auditStatusQuery.isLoading
                  ? "Checking backend audit endpoint…"
                  : auditStatusQuery.isError
                    ? "Backend audit endpoint unavailable"
                    : auditStatusQuery.data?.message}
              </span>
            </div>
            <label className="block">
              <span className="mb-1 block text-xs text-muted-foreground">
                Paste command/config evidence
              </span>
              <textarea
                value={evidence}
                onChange={(e) => {
                  setEvidence(e.target.value);
                  setResult(null);
                  auditMutation.reset();
                }}
                placeholder="Paste relevant output, for example: sshd_config lines, ufw status, stat -c '%a %n' /etc/sudoers /etc/shadow, apt list --upgradable"
                className="h-52 w-full rounded-md border border-border bg-surface-muted p-3 font-mono text-xs text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </label>
            {auditMutation.isError && (
              <div className="rounded-md border border-destructive/30 bg-destructive/5 px-3 py-2 text-xs text-destructive">
                Could not analyze Linux evidence. Make sure the backend is running.
              </div>
            )}
          </div>
        </Section>

        <Section
          title="Import CIS auditor JSON"
          description="Import machine-readable output from a compatible CIS hardening auditor."
        >
          <div className="p-4 space-y-3">
            <textarea
              value={cisJson}
              onChange={(event) => {
                setCisJson(event.target.value);
                cisImportMutation.reset();
              }}
              placeholder='Paste the report JSON containing "hostname", "summary", and "controls".'
              className="h-40 w-full rounded-md border border-border bg-surface-muted p-3 font-mono text-xs"
            />
            <div className="flex items-center gap-3">
              <Btn
                variant="outline"
                disabled={!cisJson.trim() || cisImportMutation.isPending}
                onClick={() => cisImportMutation.mutate(cisJson)}
              >
                {cisImportMutation.isPending ? "Importing…" : "Import CIS report"}
              </Btn>
              {cisImportMutation.isSuccess && (
                <span className="text-xs text-success">CIS report stored successfully.</span>
              )}
              {cisImportMutation.isError && (
                <span className="text-xs text-destructive">
                  The report is invalid or its hostname is not registered.
                </span>
              )}
            </div>
          </div>
        </Section>

        {auditStatusQuery.data?.checks?.length ? (
          <div className="rounded-md border border-border bg-surface px-4 py-3 text-xs text-muted-foreground">
            Backend audit modules linked:{" "}
            <span className="font-mono text-foreground">
              {auditStatusQuery.data.checks.join(", ")}
            </span>
          </div>
        ) : null}

        {result && summary && (
          <>
            <div className="grid gap-3 sm:grid-cols-5">
              <Stat label="Score" value={`${result.score}/100`} />
              <Stat label="Checks" value={String(summary.checks)} />
              <Stat label="Passing" value={String(summary.passed)} tone="success" />
              <Stat label="Warnings" value={String(summary.warnings)} tone="warning" />
              <Stat label="Failing" value={String(summary.failed)} tone="danger" />
            </div>

            <div className="space-y-6">
              {result.groups.map((g) => (
                <Section key={g.title} title={g.title}>
                  <ul className="divide-y divide-border">
                    {g.checks.map((c) => (
                      <li key={c.id} className="flex items-start gap-3 px-4 py-3">
                        <span className="mt-0.5">{icon(c.status)}</span>
                        <div className="min-w-0 flex-1">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="text-sm font-medium text-foreground">{c.label}</span>
                            {badge(c.status)}
                          </div>
                          <p className="text-xs text-muted-foreground mt-0.5">{c.note}</p>
                          {c.evidence && (
                            <p className="mt-1 font-mono text-[11px] text-muted-foreground">
                              Evidence: {c.evidence}
                            </p>
                          )}
                        </div>
                      </li>
                    ))}
                  </ul>
                </Section>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function Stat({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "success" | "warning" | "danger";
}) {
  const color =
    tone === "success"
      ? "text-success"
      : tone === "warning"
        ? "text-warning"
        : tone === "danger"
          ? "text-destructive"
          : "text-foreground";
  return (
    <div className="rounded-md border border-border bg-surface px-4 py-3">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className={`mt-1 text-xl font-semibold ${color}`}>{value}</div>
    </div>
  );
}
