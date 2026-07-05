import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { PageHeader, Section, Btn } from "@/components/ui/page";
import { Badge, StatusDot } from "@/components/ui/badge-tone";
import { API_BASE_URL, api } from "@/api/client";

export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [
      { title: "Settings — CyberLab Sentinel" },
      { name: "description", content: "Profile, backend, notifications, and lab configuration." },
    ],
  }),
  component: SettingsPage,
});

function SettingsPage() {
  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: api.health,
    refetchInterval: 30000,
  });
  const apiOnline = healthQuery.data?.status === "healthy";

  return (
    <div>
      <PageHeader
        eyebrow="Configuration"
        title="Settings"
        description="Manage your profile, backend connection, notifications, and lab-wide parameters."
      />

      <div className="container-page py-6 grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Section title="Profile">
            <div className="p-5 grid gap-4 sm:grid-cols-2">
              <Field label="Full name" defaultValue="A. Bensalem" />
              <Field label="Role" defaultValue="Lab administrator" />
              <Field label="Email" defaultValue="admin@cyberlab.internal" type="email" />
              <Field label="Department" defaultValue="Computer Science" />
              <div className="sm:col-span-2 flex justify-end">
                <Btn>Save profile</Btn>
              </div>
            </div>
          </Section>

          <Section title="Notification preferences">
            <div className="p-5 space-y-3">
              <Toggle label="Critical alerts by email" defaultChecked />
              <Toggle label="Daily summary digest" defaultChecked />
              <Toggle label="Report ready notifications" defaultChecked />
              <Toggle label="Machine offline notifications" />
              <div className="pt-2 flex justify-end">
                <Btn>Save preferences</Btn>
              </div>
            </div>
          </Section>

          <Section title="Lab configuration">
            <div className="p-5 grid gap-4 sm:grid-cols-2">
              <Field label="Lab identifier" defaultValue="cyberlab-01" />
              <Field label="Time zone" defaultValue="Africa/Algiers" />
              <Field label="Audit frequency" defaultValue="Every 6 hours" />
              <Field label="Log retention (days)" defaultValue="90" />
              <div className="sm:col-span-2 flex justify-end">
                <Btn>Save configuration</Btn>
              </div>
            </div>
          </Section>
        </div>

        <div className="space-y-6">
          <Section title="Backend status">
            <div className="p-5 space-y-3 text-sm">
              <Row
                label="API"
                value={
                  <span className="inline-flex items-center gap-1.5">
                    <StatusDot
                      tone={apiOnline ? "success" : healthQuery.isLoading ? "neutral" : "warning"}
                    />
                    {apiOnline ? "Online" : healthQuery.isLoading ? "Checking" : "Unavailable"}
                  </span>
                }
              />
              <Row
                label="Endpoint"
                value={<span className="font-mono text-xs">{API_BASE_URL}</span>}
              />
              <Row
                label="Health route"
                value={<span className="font-mono text-xs">/health</span>}
              />
              <Row
                label="Sentinel agent"
                value={
                  <Badge tone={apiOnline ? "success" : "warning"}>
                    {apiOnline ? "Ready" : "Pending"}
                  </Badge>
                }
              />
              <Row
                label="Log ingestion"
                value={
                  <span className="inline-flex items-center gap-1.5">
                    <StatusDot tone={apiOnline ? "success" : "neutral"} />
                    {apiOnline ? "API linked" : "Waiting for API"}
                  </span>
                }
              />
              <div className="pt-2">
                <Btn variant="outline" className="w-full" onClick={() => healthQuery.refetch()}>
                  Run connectivity test
                </Btn>
              </div>
            </div>
          </Section>

          <Section title="Danger zone">
            <div className="p-5 space-y-3 text-sm">
              <p className="text-muted-foreground">
                Rebuilding baselines discards current fingerprints and re-scans every enrolled
                machine. Use during off-hours.
              </p>
              <Btn variant="danger" className="w-full">
                Rebuild baselines
              </Btn>
            </div>
          </Section>
        </div>
      </div>
    </div>
  );
}

function Field({
  label,
  defaultValue,
  type = "text",
}: {
  label: string;
  defaultValue?: string;
  type?: string;
}) {
  return (
    <label className="text-sm">
      <span className="block text-xs text-muted-foreground mb-1">{label}</span>
      <input
        type={type}
        defaultValue={defaultValue}
        className="h-9 w-full rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring"
      />
    </label>
  );
}

function Toggle({ label, defaultChecked }: { label: string; defaultChecked?: boolean }) {
  return (
    <label className="flex items-center justify-between gap-4 rounded-md border border-border bg-surface px-3 py-2.5 text-sm">
      <span className="text-foreground">{label}</span>
      <input
        type="checkbox"
        defaultChecked={defaultChecked}
        className="h-4 w-4 accent-[var(--color-primary)]"
      />
    </label>
  );
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-foreground">{value}</span>
    </div>
  );
}
