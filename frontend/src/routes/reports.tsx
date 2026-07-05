import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { Download, FileText, Plus } from "lucide-react";
import { PageHeader, Section, Btn } from "@/components/ui/page";
import { Badge } from "@/components/ui/badge-tone";
import { api, type ReportApiItem } from "@/api/client";

export const Route = createFileRoute("/reports")({
  head: () => ({
    meta: [
      { title: "Reports — CyberLab Sentinel" },
      {
        name: "description",
        content: "Generated security and audit reports for the lab environment.",
      },
    ],
  }),
  component: ReportsPage,
});

type Report = {
  id: string;
  type: string;
  date: string;
  status: "ready" | "generating" | "failed";
  score: number | null;
  size: string;
};

function normalizeReport(report: ReportApiItem): Report {
  return {
    id: String(report.id),
    type: report.type ?? report.title ?? `Report ${report.id}`,
    date: report.date ?? report.created_at ?? "just now",
    status:
      report.status === "generating" ||
      report.status === "failed" ||
      report.status === "ready" ||
      report.status === "generated"
        ? report.status === "generated"
          ? "ready"
          : report.status
        : "ready",
    score: typeof report.score === "number" ? report.score : null,
    size: report.size ?? "PDF",
  };
}

function statusBadge(s: Report["status"]) {
  if (s === "ready") return <Badge tone="success">Ready</Badge>;
  if (s === "generating") return <Badge tone="info">Generating…</Badge>;
  return <Badge tone="danger">Failed</Badge>;
}

function ReportsPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["reports"],
    queryFn: api.reports,
  });
  const reports = data?.items?.map(normalizeReport) ?? [];

  return (
    <div>
      <PageHeader
        eyebrow="Documentation"
        title="Reports"
        description="Auditable records of the lab's security posture. Reports can be downloaded and shared with stakeholders."
        actions={
          <Btn>
            <Plus className="h-4 w-4" /> Generate report
          </Btn>
        }
      />

      <div className="container-page py-6 space-y-6">
        {(isLoading || isError) && (
          <div className="rounded-md border border-border bg-surface px-4 py-3 text-xs text-muted-foreground">
            {isLoading ? "Loading backend reports…" : "Backend reports unavailable."}
          </div>
        )}
        <Section title="Available reports">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-surface-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                  <th className="px-4 py-2.5 font-medium">Report</th>
                  <th className="px-4 py-2.5 font-medium">Date</th>
                  <th className="px-4 py-2.5 font-medium">Status</th>
                  <th className="px-4 py-2.5 font-medium">Score</th>
                  <th className="px-4 py-2.5 font-medium">Size</th>
                  <th className="px-4 py-2.5 font-medium text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {reports.map((r) => (
                  <tr key={r.id} className="hover:bg-surface-muted/60">
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2.5">
                        <FileText className="h-4 w-4 text-muted-foreground shrink-0" />
                        <div>
                          <div className="font-medium text-foreground">{r.type}</div>
                          <div className="font-mono text-xs text-muted-foreground">{r.id}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{r.date}</td>
                    <td className="px-4 py-3">{statusBadge(r.status)}</td>
                    <td className="px-4 py-3">
                      {r.score !== null ? (
                        <span
                          className={`font-mono ${r.score >= 85 ? "text-success" : r.score >= 70 ? "text-warning" : "text-destructive"}`}
                        >
                          {r.score}/100
                        </span>
                      ) : (
                        <span className="text-muted-foreground">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{r.size}</td>
                    <td className="px-4 py-3 text-right">
                      <Btn variant="outline" size="sm">
                        <Download className="h-3.5 w-3.5" /> Download
                      </Btn>
                    </td>
                  </tr>
                ))}
                {reports.length === 0 && (
                  <tr>
                    <td
                      colSpan={6}
                      className="px-4 py-10 text-center text-sm text-muted-foreground"
                    >
                      {isError
                        ? "Reports could not be loaded from the backend."
                        : "No generated reports are stored yet."}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </Section>

        <Section title="Generate a new report" description="Compose a report from current data">
          <div className="p-5 grid gap-4 sm:grid-cols-2">
            <label className="text-sm">
              <span className="block text-xs text-muted-foreground mb-1">Report type</span>
              <select className="h-9 w-full rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring">
                <option>Weekly security summary</option>
                <option>Linux hardening audit</option>
                <option>Web audit report</option>
                <option>SSH activity report</option>
                <option>Machine inventory snapshot</option>
              </select>
            </label>
            <label className="text-sm">
              <span className="block text-xs text-muted-foreground mb-1">Scope</span>
              <select className="h-9 w-full rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring">
                <option>Entire lab</option>
                <option>Room A-101</option>
                <option>Room A-102</option>
                <option>Servers only</option>
              </select>
            </label>
            <div className="sm:col-span-2 flex justify-end">
              <Btn>
                <Plus className="h-4 w-4" /> Generate
              </Btn>
            </div>
          </div>
        </Section>
      </div>
    </div>
  );
}
