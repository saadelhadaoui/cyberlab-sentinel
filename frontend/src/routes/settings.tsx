import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";

import { API_BASE_URL, API_PREFIX, api } from "@/api/client";
import { Badge, StatusDot } from "@/components/ui/badge-tone";
import { Btn, PageHeader, Section } from "@/components/ui/page";

export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [
      { title: "Settings — CyberLab Sentinel" },
      { name: "description", content: "Account and deployment configuration." },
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
  const userQuery = useQuery({
    queryKey: ["current-user"],
    queryFn: api.me,
    retry: false,
  });
  const apiOnline = healthQuery.data?.status === "healthy";
  const endpoint =
    API_BASE_URL || (typeof window === "undefined" ? "Same origin" : window.location.origin);

  return (
    <div>
      <PageHeader
        eyebrow="Configuration"
        title="Settings"
        description="Account details and runtime configuration reported by this deployment."
      />

      <div className="container-page grid gap-6 py-6 lg:grid-cols-2">
        <Section title="Signed-in account">
          <div className="space-y-3 p-5 text-sm">
            <Row label="Username" value={userQuery.data?.username ?? "Unavailable"} />
            <Row label="Email" value={userQuery.data?.email ?? "Unavailable"} />
            <Row
              label="Role"
              value={
                <Badge tone={userQuery.data?.role === "admin" ? "info" : "neutral"}>
                  {userQuery.data?.role ?? "Unknown"}
                </Badge>
              }
            />
            <Row label="Account" value={userQuery.data?.is_active ? "Active" : "Unavailable"} />
            {userQuery.isError && (
              <p className="text-xs text-destructive">
                Account details could not be loaded. Sign in again if your session expired.
              </p>
            )}
          </div>
        </Section>

        <Section title="Backend status">
          <div className="space-y-3 p-5 text-sm">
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
            <Row label="Endpoint" value={<Code>{endpoint}</Code>} />
            <Row label="API prefix" value={<Code>{API_PREFIX}</Code>} />
            <Row label="Environment" value={healthQuery.data?.environment ?? "Unavailable"} />
            <Row label="Version" value={healthQuery.data?.version ?? "Unavailable"} />
            <div className="pt-2">
              <Btn variant="outline" className="w-full" onClick={() => healthQuery.refetch()}>
                Run connectivity test
              </Btn>
            </div>
          </div>
        </Section>

        <Section title="Deployment configuration" className="lg:col-span-2">
          <p className="p-5 text-sm leading-relaxed text-muted-foreground">
            Database credentials, signing keys, allowed browser origins, bootstrap administrator,
            and public API location are managed through environment variables. They are not stored
            or editable in the browser.
          </p>
        </Section>
      </div>
    </div>
  );
}

function Code({ children }: { children: React.ReactNode }) {
  return <span className="font-mono text-xs">{children}</span>;
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-right text-foreground">{value}</span>
    </div>
  );
}
