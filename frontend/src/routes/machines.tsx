import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Filter, Plus, Search } from "lucide-react";
import { PageHeader, Btn } from "@/components/ui/page";
import { Badge, StatusDot } from "@/components/ui/badge-tone";
import { api, type MachineApiItem } from "@/api/client";

export const Route = createFileRoute("/machines")({
  head: () => ({
    meta: [
      { title: "Machines — CyberLab Sentinel" },
      {
        name: "description",
        content: "Inventory of supervised lab machines with status and risk levels.",
      },
    ],
  }),
  component: MachinesPage,
});

type Machine = {
  id: string;
  name: string;
  ip: string;
  os: string;
  status: "online" | "offline" | "attention";
  lastCheck: string;
  risk: "low" | "medium" | "high";
  location: string;
};

function normalizeMachine(machine: MachineApiItem): Machine {
  const status =
    machine.status === "active"
      ? "online"
      : machine.status === "audit_due"
        ? "attention"
        : machine.status;
  const risk =
    machine.risk === "medium" || machine.risk === "high" || machine.risk === "low"
      ? machine.risk
      : status === "attention"
        ? "medium"
        : "low";

  return {
    id: String(machine.id),
    name: machine.hostname ?? machine.name ?? `machine-${machine.id}`,
    ip: machine.ip_address ?? machine.ip ?? "unknown",
    os: machine.os ?? "Unknown OS",
    status:
      status === "offline" || status === "attention" || status === "online" ? status : "online",
    lastCheck: machine.last_check ?? "stored inventory",
    risk,
    location: machine.location ?? "Lab",
  };
}

function statusTone(s: Machine["status"]) {
  if (s === "online") return "success" as const;
  if (s === "attention") return "warning" as const;
  return "neutral" as const;
}

function riskBadge(r: Machine["risk"]) {
  if (r === "high") return <Badge tone="danger">High</Badge>;
  if (r === "medium") return <Badge tone="warning">Medium</Badge>;
  return <Badge tone="success">Low</Badge>;
}

function MachinesPage() {
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<"all" | Machine["status"]>("all");
  const { data, isLoading, isError } = useQuery({
    queryKey: ["machines"],
    queryFn: api.machines,
  });
  const machines = useMemo(() => data?.items?.map(normalizeMachine) ?? [], [data]);

  const filtered = useMemo(() => {
    return machines.filter((m) => {
      if (statusFilter !== "all" && m.status !== statusFilter) return false;
      if (!query) return true;
      const q = query.toLowerCase();
      return m.name.toLowerCase().includes(q) || m.ip.includes(q) || m.os.toLowerCase().includes(q);
    });
  }, [machines, query, statusFilter]);

  return (
    <div>
      <PageHeader
        eyebrow="Inventory"
        title="Machines"
        description="Every host supervised by the Sentinel agent. Filter by status, search by name, IP, or OS."
        actions={
          <>
            <Btn variant="outline">
              <Filter className="h-4 w-4" /> Export CSV
            </Btn>
            <Btn>
              <Plus className="h-4 w-4" /> Enroll machine
            </Btn>
          </>
        }
      />

      <div className="container-page py-6 space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative min-w-[240px] flex-1 max-w-md">
            <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search machines, IPs, OS…"
              className="h-9 w-full rounded-md border border-border bg-surface pl-8 pr-3 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>
          <div className="flex items-center gap-1 rounded-md border border-border bg-surface p-0.5 text-xs">
            {(["all", "online", "attention", "offline"] as const).map((s) => (
              <button
                key={s}
                onClick={() => setStatusFilter(s)}
                className={`px-3 py-1.5 rounded-[4px] capitalize transition-colors ${
                  statusFilter === s
                    ? "bg-secondary text-secondary-foreground font-medium"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                {s}
              </button>
            ))}
          </div>
          <span className="text-xs text-muted-foreground ml-auto">
            {isLoading ? "Loading machines…" : `${filtered.length} of ${machines.length} machines`}
            {isError ? " · backend unavailable" : ""}
          </span>
        </div>

        <div className="surface-panel overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-surface-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                  <th className="px-4 py-2.5 font-medium">Machine</th>
                  <th className="px-4 py-2.5 font-medium">IP address</th>
                  <th className="px-4 py-2.5 font-medium">OS</th>
                  <th className="px-4 py-2.5 font-medium">Status</th>
                  <th className="px-4 py-2.5 font-medium">Last check</th>
                  <th className="px-4 py-2.5 font-medium">Risk</th>
                  <th className="px-4 py-2.5 font-medium">Location</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filtered.map((m) => (
                  <tr key={m.id} className="hover:bg-surface-muted/60">
                    <td className="px-4 py-2.5 font-medium text-foreground">{m.name}</td>
                    <td className="px-4 py-2.5 font-mono text-xs text-muted-foreground">{m.ip}</td>
                    <td className="px-4 py-2.5 text-muted-foreground">{m.os}</td>
                    <td className="px-4 py-2.5">
                      <span className="inline-flex items-center gap-1.5 capitalize">
                        <StatusDot tone={statusTone(m.status)} />
                        {m.status}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-muted-foreground">{m.lastCheck}</td>
                    <td className="px-4 py-2.5">{riskBadge(m.risk)}</td>
                    <td className="px-4 py-2.5 text-muted-foreground">{m.location}</td>
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr>
                    <td
                      colSpan={7}
                      className="px-4 py-10 text-center text-sm text-muted-foreground"
                    >
                      {isError
                        ? "Machines could not be loaded from the backend."
                        : machines.length
                          ? "No machines match your filters."
                          : "No machines are registered in the inventory yet."}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
