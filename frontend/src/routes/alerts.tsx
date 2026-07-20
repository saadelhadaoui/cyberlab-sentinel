import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, ChevronRight, ShieldBan } from "lucide-react";
import { PageHeader, Btn, Section } from "@/components/ui/page";
import { SeverityBadge, Badge } from "@/components/ui/badge-tone";
import { api, type AlertApiItem } from "@/api/client";

export const Route = createFileRoute("/alerts")({
  head: () => ({
    meta: [
      { title: "Alerts — CyberLab Sentinel" },
      { name: "description", content: "Security alerts across the supervised lab environment." },
    ],
  }),
  component: AlertsPage,
});

type Sev = "critical" | "high" | "medium" | "low" | "info";
type AlertRow = {
  id: string;
  backendId?: number | string;
  severity: Sev;
  title: string;
  source: string;
  machine: string;
  time: string;
  status: "open" | "investigating" | "resolved";
  detail: string;
  recommendation: string;
  machineId?: number;
};

function normalizeSeverity(value: string): Sev {
  return value === "critical" ||
    value === "high" ||
    value === "medium" ||
    value === "low" ||
    value === "info"
    ? value
    : "info";
}

function normalizeStatus(alert: AlertApiItem): AlertRow["status"] {
  if (alert.is_resolved) return "resolved";
  if (alert.status === "resolved" || alert.status === "investigating" || alert.status === "open")
    return alert.status;
  return "open";
}

function normalizeAlert(alert: AlertApiItem, index: number): AlertRow {
  return {
    id: String(alert.id ?? alert.rule_id ?? `A-${index + 1}`),
    backendId: alert.id,
    severity: normalizeSeverity(alert.severity),
    title: alert.title,
    source: alert.source ?? alert.source_ip ?? alert.username ?? "sentinel",
    machine: alert.machine ?? alert.host ?? "lab",
    time: alert.created_at ?? alert.timestamp ?? "just now",
    status: normalizeStatus(alert),
    detail: alert.detail ?? alert.description ?? "No detail was provided by the backend.",
    recommendation:
      alert.recommendation ??
      (alert.severity === "high" || alert.severity === "critical"
        ? "Review the related system and apply the recommended hardening controls."
        : "Review during the next maintenance window."),
    machineId: alert.machine_id ?? undefined,
  };
}

function statusBadge(s: AlertRow["status"]) {
  if (s === "open") return <Badge tone="warning">Open</Badge>;
  if (s === "investigating") return <Badge tone="info">Investigating</Badge>;
  return <Badge tone="success">Resolved</Badge>;
}

function AlertsPage() {
  const queryClient = useQueryClient();
  const { data, isLoading, isError } = useQuery({
    queryKey: ["alerts"],
    queryFn: api.alerts,
  });
  const alerts = useMemo(() => data?.items?.map(normalizeAlert) ?? [], [data]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [streamStatus, setStreamStatus] = useState<"connecting" | "live" | "offline">("connecting");
  const selected = alerts.find((alert) => alert.id === selectedId) ?? alerts[0] ?? null;
  const resolveMutation = useMutation({
    mutationFn: api.resolveAlert,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["alerts"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
  const proposeMutation = useMutation({
    mutationFn: (alert: AlertRow) => {
      if (!alert.machineId || alert.backendId === undefined) {
        throw new Error("This alert is not linked to a collector machine.");
      }
      return api.proposeResponseAction({
        machine_id: alert.machineId,
        alert_id: Number(alert.backendId),
        action_type: "block_ip",
        target: alert.source,
        reason: `Contain source associated with ${alert.title}`,
      });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["response-actions"] }),
  });

  useEffect(() => {
    const controller = new AbortController();
    setStreamStatus("connecting");
    api
      .streamAlerts(
        () => {
          void queryClient.invalidateQueries({ queryKey: ["alerts"] });
          void queryClient.invalidateQueries({ queryKey: ["dashboard"] });
        },
        controller.signal,
        () => setStreamStatus("live"),
      )
      .catch(() => {
        if (!controller.signal.aborted) setStreamStatus("offline");
      });
    return () => controller.abort();
  }, [queryClient]);

  return (
    <div>
      <PageHeader
        eyebrow="Security"
        title="Alerts"
        description="Signals raised by log analysis, audits, and authorized collectors across all supervised systems."
        actions={
          <Badge tone={streamStatus === "live" ? "success" : "warning"}>
            Alert stream: {streamStatus}
          </Badge>
        }
      />

      <div className="container-page py-6">
        <div className="grid gap-4 lg:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
          <div className="surface-panel overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-surface-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                    <th className="px-4 py-2.5 font-medium">Severity</th>
                    <th className="px-4 py-2.5 font-medium">Alert</th>
                    <th className="px-4 py-2.5 font-medium hidden md:table-cell">Machine</th>
                    <th className="px-4 py-2.5 font-medium hidden lg:table-cell">Source</th>
                    <th className="px-4 py-2.5 font-medium">Status</th>
                    <th className="px-4 py-2.5"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {alerts.map((a) => (
                    <tr
                      key={a.id}
                      onClick={() => setSelectedId(a.id)}
                      className={`cursor-pointer transition-colors ${selected?.id === a.id ? "bg-secondary/40" : "hover:bg-surface-muted/60"}`}
                    >
                      <td className="px-4 py-3">
                        <SeverityBadge severity={a.severity} />
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-foreground">{a.title}</div>
                        <div className="text-xs text-muted-foreground font-mono">
                          {a.id} · {a.time}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-muted-foreground hidden md:table-cell">
                        {a.machine}
                      </td>
                      <td className="px-4 py-3 font-mono text-xs text-muted-foreground hidden lg:table-cell">
                        {a.source}
                      </td>
                      <td className="px-4 py-3">{statusBadge(a.status)}</td>
                      <td className="px-4 py-3 text-muted-foreground">
                        <ChevronRight className="h-4 w-4" />
                      </td>
                    </tr>
                  ))}
                  {alerts.length === 0 && (
                    <tr>
                      <td
                        colSpan={6}
                        className="px-4 py-10 text-center text-sm text-muted-foreground"
                      >
                        {isError
                          ? "Alerts could not be loaded from the backend."
                          : "No alerts have been generated yet. Run log analysis or audits to create findings."}
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
            {(isLoading || isError) && (
              <div className="border-t border-border px-4 py-2 text-xs text-muted-foreground">
                {isLoading ? "Loading backend alerts…" : "Backend alerts unavailable."}
              </div>
            )}
          </div>

          <Section
            title={selected ? `Alert detail · ${selected.id}` : "Alert detail"}
            description={selected?.time}
          >
            <div className="p-5 space-y-4">
              {selected ? (
                <>
                  <div className="flex items-center gap-2 flex-wrap">
                    <SeverityBadge severity={selected.severity} />
                    {statusBadge(selected.status)}
                  </div>
                  <div>
                    <h3 className="text-base font-semibold text-foreground">{selected.title}</h3>
                    <p className="mt-0.5 text-xs text-muted-foreground">
                      <span className="font-mono">{selected.source}</span> — {selected.machine}
                    </p>
                  </div>
                  <div>
                    <div className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-1">
                      Details
                    </div>
                    <p className="text-sm text-foreground leading-relaxed">{selected.detail}</p>
                  </div>
                  <div>
                    <div className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-1">
                      Recommendation
                    </div>
                    <p className="text-sm text-foreground leading-relaxed">
                      {selected.recommendation}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2 pt-2 border-t border-border">
                    <Btn
                      disabled={
                        selected.status === "resolved" ||
                        selected.backendId === undefined ||
                        resolveMutation.isPending
                      }
                      onClick={() =>
                        selected.backendId !== undefined &&
                        resolveMutation.mutate(selected.backendId)
                      }
                    >
                      <CheckCircle2 className="h-4 w-4" /> Mark resolved
                    </Btn>
                    <Btn
                      variant="outline"
                      disabled={
                        !selected.machineId ||
                        selected.backendId === undefined ||
                        selected.source === "sentinel" ||
                        proposeMutation.isPending
                      }
                      onClick={() => proposeMutation.mutate(selected)}
                    >
                      <ShieldBan className="h-4 w-4" /> Propose IP block
                    </Btn>
                  </div>
                  {resolveMutation.isError && (
                    <p className="text-xs text-destructive">The alert could not be updated.</p>
                  )}
                  {proposeMutation.isSuccess && (
                    <p className="text-xs text-success">
                      Response action submitted for administrator approval.
                    </p>
                  )}
                  {proposeMutation.isError && (
                    <p className="text-xs text-destructive">{proposeMutation.error.message}</p>
                  )}
                </>
              ) : (
                <p className="text-sm text-muted-foreground">
                  Select an alert after the backend returns stored findings.
                </p>
              )}
            </div>
          </Section>
        </div>
      </div>
    </div>
  );
}
