import { createFileRoute, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  FileSearch,
  Globe,
  HardDrive,
  ScrollText,
  ShieldAlert,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import { SeverityBadge, StatusDot } from "@/components/ui/badge-tone";
import { Section, Btn } from "@/components/ui/page";
import { api } from "@/api/client";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Overview — CyberLab Sentinel" },
      {
        name: "description",
        content:
          "Operational overview of your computer lab's security posture, machines, alerts, and audits.",
      },
    ],
  }),
  component: OverviewPage,
});

type Severity = "critical" | "high" | "medium" | "low" | "info";

function normalizeSeverity(value?: string): Severity {
  return value === "critical" ||
    value === "high" ||
    value === "medium" ||
    value === "low" ||
    value === "info"
    ? value
    : "info";
}

function OverviewPage() {
  const userQuery = useQuery({ queryKey: ["current-user"], queryFn: api.me, retry: false });
  const dashboardQuery = useQuery({ queryKey: ["dashboard"], queryFn: api.dashboard });
  const alertsQuery = useQuery({ queryKey: ["alerts"], queryFn: api.alerts });
  const machinesQuery = useQuery({
    queryKey: ["machines"],
    queryFn: api.machines,
    refetchInterval: 10_000,
  });
  const recommendationsQuery = useQuery({
    queryKey: ["recommendations"],
    queryFn: api.recommendations,
  });

  const dashboard = dashboardQuery.data;
  const activeAlerts = alertsQuery.data?.items?.length ?? dashboard?.open_alerts ?? 0;
  const criticalAlerts =
    alertsQuery.data?.items?.filter((alert) => alert.severity === "critical").length ??
    dashboard?.critical_alerts ??
    0;
  const machines = machinesQuery.data?.items ?? [];
  const machineCount = machines.length || dashboard?.machines || 0;
  const onlineMachines = machines.filter(
    (machine) => machine.connectivity_status === "online",
  ).length;
  const attentionMachines = machines.filter(
    (machine) => machine.connectivity_status !== "online",
  ).length;
  const averageScore = dashboard?.average_security_score ?? 0;
  const overviewStats = [
    {
      label: "Lab posture",
      value: `${averageScore} / 100`,
      hint: averageScore >= 80 ? "Good - review open items" : "Needs attention",
      tone: averageScore >= 80 ? ("success" as const) : ("warning" as const),
    },
    {
      label: "Machines tracked",
      value: String(machineCount),
      hint: machinesQuery.isError ? "Backend unavailable" : `${onlineMachines} active`,
      tone: "neutral" as const,
    },
    {
      label: "Active alerts",
      value: String(activeAlerts),
      hint: `${criticalAlerts} critical`,
      tone: activeAlerts > 0 ? ("warning" as const) : ("success" as const),
    },
    {
      label: "API status",
      value: dashboardQuery.isError ? "Offline" : dashboardQuery.isLoading ? "Checking" : "Online",
      hint: "/api/dashboard",
      tone: dashboardQuery.isError ? ("warning" as const) : ("success" as const),
    },
  ];
  const topAlerts =
    alertsQuery.data?.items.slice(0, 3).map((alert, index) => ({
      id: String(alert.id ?? alert.rule_id ?? `A-${index + 1}`),
      severity: normalizeSeverity(alert.severity),
      title: alert.title,
      machine: alert.machine ?? alert.source_ip ?? "environment",
      ago: alert.timestamp ?? alert.created_at ?? "stored alert",
    })) ?? [];
  const recommendations =
    recommendationsQuery.data?.items.slice(0, 3).map((item) => ({
      title: item.title,
      area: item.category ?? item.area ?? "General",
      priority: normalizeSeverity(item.priority),
    })) ?? [];

  return (
    <div>
      <div className="border-b border-border bg-surface">
        <div className="container-page py-8">
          <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4 sm:flex sm:flex-wrap sm:items-end sm:justify-between">
            <div className="min-w-0">
              <p className="text-[11px] font-mono uppercase tracking-widest text-muted-foreground">
                Control room
              </p>
              <h1 className="mt-1 text-[26px] font-semibold text-foreground">
                {userQuery.data ? `Welcome, ${userQuery.data.username}` : "CyberLab Sentinel"}
              </h1>
              <p className="mt-1.5 max-w-2xl text-sm text-muted-foreground">
                Live operational overview calculated from the connected backend and stored audit
                data.
              </p>
            </div>
            <div className="shrink-0 flex flex-wrap items-center gap-2">
              <Link to="/log-analysis">
                <Btn variant="outline">
                  <ScrollText className="h-4 w-4" /> Analyze logs
                </Btn>
              </Link>
              <Link to="/reports">
                <Btn>
                  <FileSearch className="h-4 w-4" /> Generate report
                </Btn>
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="container-page py-6 space-y-6">
        {/* KPI strip */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {overviewStats.map((s) => (
            <div key={s.label} className="rounded-md border border-border bg-surface px-4 py-3.5">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs text-muted-foreground">{s.label}</span>
                <StatusDot
                  tone={
                    s.tone === "success" ? "success" : s.tone === "warning" ? "warning" : "neutral"
                  }
                />
              </div>
              <div className="mt-1.5 text-xl font-semibold text-foreground">{s.value}</div>
              <div className="mt-0.5 text-xs text-muted-foreground">{s.hint}</div>
            </div>
          ))}
        </div>

        <div className="grid gap-6 lg:grid-cols-3">
          {/* Left column */}
          <div className="lg:col-span-2 space-y-6">
            <Section
              title="Lab security posture"
              description="Composite score across supervised systems and audits"
            >
              <div className="p-5">
                <div className="flex items-end gap-6 flex-wrap">
                  <div>
                    <div className="text-4xl font-semibold text-foreground">
                      {averageScore}
                      <span className="text-xl text-muted-foreground">/100</span>
                    </div>
                    <div className="mt-1 text-sm text-muted-foreground">
                      Source: {dashboard?.score_source ?? "waiting for backend data"}
                    </div>
                  </div>
                  <div className="min-w-0 flex-1 space-y-2 text-sm">
                    <PostureBar
                      label="Current calculated posture"
                      value={averageScore}
                      tone={averageScore >= 70 ? "success" : "warning"}
                    />
                  </div>
                </div>
              </div>
            </Section>

            <Section
              title="Latest alerts"
              action={
                <Link
                  to="/alerts"
                  className="text-xs text-primary hover:underline inline-flex items-center gap-1"
                >
                  View all <ArrowRight className="h-3 w-3" />
                </Link>
              }
            >
              <ul className="divide-y divide-border">
                {topAlerts.map((a) => (
                  <li key={a.id} className="flex items-start gap-3 px-4 py-3">
                    <ShieldAlert className="mt-0.5 h-4 w-4 text-muted-foreground shrink-0" />
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-mono text-xs text-muted-foreground">{a.id}</span>
                        <SeverityBadge severity={a.severity} />
                        <span className="text-xs text-muted-foreground">· {a.ago}</span>
                      </div>
                      <p className="mt-0.5 text-sm text-foreground truncate">{a.title}</p>
                      <p className="text-xs text-muted-foreground">on {a.machine}</p>
                    </div>
                  </li>
                ))}
                {topAlerts.length === 0 && (
                  <li className="px-4 py-6 text-sm text-muted-foreground">
                    No alerts are stored yet.
                  </li>
                )}
              </ul>
            </Section>

            <Section title="Recent activity" description="Rolling audit and monitoring events">
              <div className="px-4 py-6 text-sm text-muted-foreground">
                Activity will appear here after analysis and audit events are stored.
              </div>
            </Section>
          </div>

          {/* Right column */}
          <div className="space-y-6">
            <Section title="Audit shortcuts">
              <div className="p-2">
                <ShortcutLink
                  to="/log-analysis"
                  icon={<Terminal className="h-4 w-4" />}
                  label="SSH log analysis"
                  hint="Parse auth logs"
                />
                <ShortcutLink
                  to="/web-audit"
                  icon={<Globe className="h-4 w-4" />}
                  label="Web security audit"
                  hint="Scan a URL"
                />
                <ShortcutLink
                  to="/linux-audit"
                  icon={<HardDrive className="h-4 w-4" />}
                  label="Linux hardening"
                  hint="Check configuration"
                />
                <ShortcutLink
                  to="/machines"
                  icon={<ShieldCheck className="h-4 w-4" />}
                  label="Machine inventory"
                  hint="View supervised hosts"
                />
              </div>
            </Section>

            <Section
              title="Recommended actions"
              action={
                <Link to="/recommendations" className="text-xs text-primary hover:underline">
                  View all
                </Link>
              }
            >
              <ul className="divide-y divide-border">
                {recommendations.map((r, i) => (
                  <li key={i} className="px-4 py-3">
                    <div className="flex items-center gap-2 mb-1">
                      <SeverityBadge severity={r.priority} />
                      <span className="text-[11px] text-muted-foreground">{r.area}</span>
                    </div>
                    <p className="text-sm text-foreground">{r.title}</p>
                  </li>
                ))}
                {recommendations.length === 0 && (
                  <li className="px-4 py-6 text-sm text-muted-foreground">
                    No recommendations are available yet.
                  </li>
                )}
              </ul>
            </Section>

            <Section title="Machines under supervision">
              <div className="p-4 space-y-2 text-sm">
                <Row label="Registered machines" value={String(machineCount)} />
                <Row label="Active machines" value={String(onlineMachines)} />
                <Row label="Attention needed" value={String(attentionMachines)} />
              </div>
            </Section>
          </div>
        </div>
      </div>
    </div>
  );
}

function PostureBar({
  label,
  value,
  tone = "success",
}: {
  label: string;
  value: number;
  tone?: "success" | "warning";
}) {
  const barColor = tone === "warning" ? "bg-warning" : "bg-primary";
  return (
    <div>
      <div className="flex items-center justify-between text-xs">
        <span className="text-muted-foreground">{label}</span>
        <span className="font-mono text-foreground">{value}</span>
      </div>
      <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-muted">
        <div className={`h-full ${barColor}`} style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}

function ShortcutLink({
  to,
  icon,
  label,
  hint,
}: {
  to: string;
  icon: React.ReactNode;
  label: string;
  hint: string;
}) {
  return (
    <Link
      to={to}
      className="flex items-center gap-3 rounded-md px-2.5 py-2 hover:bg-surface-muted transition-colors"
    >
      <span className="grid h-8 w-8 place-items-center rounded-md bg-secondary text-secondary-foreground">
        {icon}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block text-sm text-foreground">{label}</span>
        <span className="block text-xs text-muted-foreground">{hint}</span>
      </span>
      <ArrowRight className="h-4 w-4 text-muted-foreground" />
    </Link>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-mono text-foreground">{value}</span>
    </div>
  );
}
