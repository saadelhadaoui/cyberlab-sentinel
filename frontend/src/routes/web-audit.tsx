import { createFileRoute } from "@tanstack/react-router";
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Globe, Play, CheckCircle2, XCircle, MinusCircle } from "lucide-react";
import { PageHeader, Section, Btn } from "@/components/ui/page";
import { Badge } from "@/components/ui/badge-tone";
import { api, type HeaderAuditResponse } from "@/api/client";

export const Route = createFileRoute("/web-audit")({
  head: () => ({
    meta: [
      { title: "Web Audit — CyberLab Sentinel" },
      {
        name: "description",
        content: "Run a web security audit against a URL and review missing protections.",
      },
    ],
  }),
  component: WebAuditPage,
});

type Check = { name: string; status: "pass" | "fail" | "warn"; detail: string; fix?: string };

function headerChecksFromResult(result: HeaderAuditResponse): Check[] {
  if (result.findings?.length) {
    return result.findings.map((finding) => ({
      name: finding.header,
      status: finding.status === "ok" ? "pass" : finding.status === "weak" ? "warn" : "fail",
      detail: finding.note,
      fix:
        finding.status === "ok"
          ? undefined
          : `Configure an effective ${finding.header} HTTP security header on this service.`,
    }));
  }
  return [...result.present_headers, ...result.missing_headers].map((header) => {
    const missing = result.missing_headers.includes(header);
    return {
      name: header,
      status: missing ? "fail" : "pass",
      detail: missing ? "Header is missing." : "Header is present.",
      fix: missing ? `Configure the ${header} HTTP security header on this service.` : undefined,
    };
  });
}

function statusIcon(s: Check["status"]) {
  if (s === "pass") return <CheckCircle2 className="h-4 w-4 text-success" />;
  if (s === "fail") return <XCircle className="h-4 w-4 text-destructive" />;
  return <MinusCircle className="h-4 w-4 text-warning" />;
}

function statusBadge(s: Check["status"]) {
  if (s === "pass") return <Badge tone="success">Pass</Badge>;
  if (s === "fail") return <Badge tone="danger">Fail</Badge>;
  return <Badge tone="warning">Warn</Badge>;
}

function WebAuditPage() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<HeaderAuditResponse | null>(null);
  const auditMutation = useMutation({
    mutationFn: api.scanWebUrl,
    onSuccess: setResult,
  });
  const checks = result ? headerChecksFromResult(result) : [];

  return (
    <div>
      <PageHeader
        eyebrow="Audit"
        title="Web security audit"
        description="Scan an internal or external URL for common protective controls and misconfigurations."
      />

      <div className="container-page py-6 space-y-6">
        <Section title="Target URL">
          <div className="p-4">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                auditMutation.mutate(url);
              }}
              className="flex flex-wrap items-center gap-2"
            >
              <div className="relative min-w-[280px] flex-1">
                <Globe className="absolute left-2.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <input
                  value={url}
                  onChange={(e) => {
                    setUrl(e.target.value);
                    setResult(null);
                    auditMutation.reset();
                  }}
                  placeholder="https://example.com"
                  className="h-10 w-full rounded-md border border-border bg-surface pl-8 pr-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
              <Btn type="submit" disabled={auditMutation.isPending || !url.trim()}>
                <Play className="h-4 w-4" /> {auditMutation.isPending ? "Auditing…" : "Run audit"}
              </Btn>
            </form>
            {auditMutation.isError && (
              <div className="mt-3 rounded-md border border-destructive/30 bg-destructive/5 px-3 py-2 text-xs text-destructive">
                Could not run the header audit. Make sure the backend is running on the configured
                API URL.
              </div>
            )}
          </div>
        </Section>

        {result && (
          <>
            <div className="surface-panel p-5">
              <div className="flex flex-wrap items-end gap-6">
                <div>
                  <div className="text-xs text-muted-foreground">Overall score</div>
                  <div className="mt-1 text-4xl font-semibold text-foreground">
                    {result.score}
                    <span className="text-xl text-muted-foreground">/100</span>
                  </div>
                  {result.grade && (
                    <div className="mt-1 text-sm font-medium text-foreground">
                      Grade {result.grade}
                    </div>
                  )}
                  <div className="mt-1 text-sm text-muted-foreground">
                    {result.missing_headers.length} failing checks · {result.present_headers.length}{" "}
                    passing
                  </div>
                </div>
                <div className="min-w-0 flex-1">
                  <div className="text-xs text-muted-foreground">Target</div>
                  <div className="font-mono text-sm text-foreground truncate">
                    {result.final_url ?? result.target_url ?? url}
                  </div>
                  {typeof result.http_status === "number" && (
                    <div className="mt-1 text-xs text-muted-foreground">
                      HTTP status {result.http_status}
                    </div>
                  )}
                  <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-muted">
                    <div className="h-full bg-primary" style={{ width: `${result.score}%` }} />
                  </div>
                </div>
              </div>
            </div>

            <ChecklistSection title="Security headers" checks={checks} />

            <Section title="Suggested fixes">
              <ol className="divide-y divide-border">
                {checks
                  .filter((c) => c.fix)
                  .map((c, i) => (
                    <li key={i} className="px-4 py-3 text-sm">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-mono text-xs text-muted-foreground">#{i + 1}</span>
                        <span className="font-medium text-foreground">{c.name}</span>
                        {statusBadge(c.status)}
                      </div>
                      <p className="text-muted-foreground">{c.fix}</p>
                    </li>
                  ))}
                {checks.every((c) => !c.fix) && (
                  <li className="px-4 py-6 text-sm text-muted-foreground">
                    No missing security headers were reported.
                  </li>
                )}
              </ol>
            </Section>
          </>
        )}
      </div>
    </div>
  );
}

function ChecklistSection({ title, checks }: { title: string; checks: Check[] }) {
  return (
    <Section title={title}>
      <ul className="divide-y divide-border">
        {checks.map((c) => (
          <li key={c.name} className="flex items-start gap-3 px-4 py-3">
            <span className="mt-0.5 shrink-0">{statusIcon(c.status)}</span>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-sm font-medium text-foreground">{c.name}</span>
                {statusBadge(c.status)}
              </div>
              <p className="mt-0.5 text-sm text-muted-foreground">{c.detail}</p>
            </div>
          </li>
        ))}
      </ul>
    </Section>
  );
}
