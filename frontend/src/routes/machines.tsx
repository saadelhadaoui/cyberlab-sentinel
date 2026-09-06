import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Filter, Plus, Search, Trash2 } from "lucide-react";
import { PageHeader, Btn, Section } from "@/components/ui/page";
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
  risk: "low" | "medium" | "high" | null;
  location: string;
};

function normalizeMachine(machine: MachineApiItem): Machine {
  const status = machine.connectivity_status;
  const risk =
    machine.risk === "medium" || machine.risk === "high" || machine.risk === "low"
      ? machine.risk
      : null;

  return {
    id: String(machine.id),
    name: machine.hostname ?? machine.name ?? `machine-${machine.id}`,
    ip: machine.ip_address ?? machine.ip ?? "unknown",
    os: machine.os ?? "Unknown OS",
    status:
      status === "offline" || status === "attention" || status === "online" ? status : "offline",
    lastCheck: machine.last_check ? new Date(machine.last_check).toLocaleString() : "Never",
    risk,
    location: machine.location ?? "—",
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
  if (r === "low") return <Badge tone="success">Low</Badge>;
  return <Badge>—</Badge>;
}

function MachinesPage() {
  const queryClient = useQueryClient();
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<"all" | Machine["status"]>("all");
  const [showEnrollment, setShowEnrollment] = useState(false);
  const [newMachine, setNewMachine] = useState({
    hostname: "",
    ip_address: "",
    operating_system: "",
    owner: "",
  });
  const { data, isLoading, isError } = useQuery({
    queryKey: ["machines"],
    queryFn: api.machines,
    refetchInterval: 10_000,
  });
  const userQuery = useQuery({ queryKey: ["current-user"], queryFn: api.me });
  const isAdmin = userQuery.data?.role === "admin";
  const machines = useMemo(() => data?.items?.map(normalizeMachine) ?? [], [data]);
  const createMutation = useMutation({
    mutationFn: api.createMachine,
    onSuccess: async () => {
      setNewMachine({ hostname: "", ip_address: "", operating_system: "", owner: "" });
      setShowEnrollment(false);
      await queryClient.invalidateQueries({ queryKey: ["machines"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
  const deleteMutation = useMutation({
    mutationFn: api.deleteMachine,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["machines"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  function exportCsv() {
    const escape = (value: string) => `"${value.replaceAll('"', '""')}"`;
    const rows = [
      ["hostname", "ip_address", "operating_system", "status"],
      ...machines.map((machine) => [machine.name, machine.ip, machine.os, machine.status]),
    ];
    const csv = rows.map((row) => row.map(escape).join(",")).join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "cyberlab-machines.csv";
    link.click();
    URL.revokeObjectURL(url);
  }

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
            <Btn variant="outline" onClick={exportCsv} disabled={!machines.length}>
              <Filter className="h-4 w-4" /> Export CSV
            </Btn>
            <Btn onClick={() => setShowEnrollment((visible) => !visible)}>
              <Plus className="h-4 w-4" /> Enroll machine
            </Btn>
          </>
        }
      />

      <div className="container-page py-6 space-y-4">
        {showEnrollment && (
          <Section title="Enroll a machine">
            <form
              className="grid gap-4 p-5 sm:grid-cols-2"
              onSubmit={(event) => {
                event.preventDefault();
                createMutation.mutate({ ...newMachine, status: "active" });
              }}
            >
              <MachineField
                label="Hostname"
                value={newMachine.hostname}
                onChange={(hostname) => setNewMachine((current) => ({ ...current, hostname }))}
              />
              <MachineField
                label="IP address"
                value={newMachine.ip_address}
                onChange={(ip_address) => setNewMachine((current) => ({ ...current, ip_address }))}
              />
              <MachineField
                label="Operating system"
                value={newMachine.operating_system}
                onChange={(operating_system) =>
                  setNewMachine((current) => ({ ...current, operating_system }))
                }
              />
              <MachineField
                label="Owner"
                value={newMachine.owner}
                required={false}
                onChange={(owner) => setNewMachine((current) => ({ ...current, owner }))}
              />
              <div className="flex items-center justify-end gap-2 sm:col-span-2">
                <Btn type="button" variant="ghost" onClick={() => setShowEnrollment(false)}>
                  Cancel
                </Btn>
                <Btn type="submit" disabled={createMutation.isPending}>
                  {createMutation.isPending ? "Enrolling…" : "Enroll"}
                </Btn>
              </div>
              {createMutation.isError && (
                <p className="text-xs text-destructive sm:col-span-2">
                  The machine could not be enrolled. Check that its hostname is unique.
                </p>
              )}
            </form>
          </Section>
        )}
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
                  {isAdmin && <th className="px-4 py-2.5 text-right font-medium">Actions</th>}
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
                    {isAdmin && (
                      <td className="px-4 py-2.5 text-right">
                        <button
                          type="button"
                          title={`Remove ${m.name}`}
                          aria-label={`Remove ${m.name}`}
                          disabled={deleteMutation.isPending}
                          onClick={() => {
                            if (
                              window.confirm(
                                `Remove ${m.name} from the inventory? Historical alerts, logs, and audits will be kept.`,
                              )
                            ) {
                              deleteMutation.mutate(m.id);
                            }
                          }}
                          className="inline-flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground transition-colors hover:bg-destructive/10 hover:text-destructive disabled:cursor-not-allowed disabled:opacity-50"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    )}
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr>
                    <td
                      colSpan={isAdmin ? 8 : 7}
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
        {deleteMutation.isError && (
          <p className="text-sm text-destructive">
            The machine could not be removed. Please try again.
          </p>
        )}
      </div>
    </div>
  );
}

function MachineField({
  label,
  value,
  onChange,
  required = true,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
}) {
  return (
    <label className="text-sm">
      <span className="mb-1 block text-xs text-muted-foreground">{label}</span>
      <input
        required={required}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="h-9 w-full rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring"
      />
    </label>
  );
}
