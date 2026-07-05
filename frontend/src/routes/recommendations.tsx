import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { PageHeader, Section } from "@/components/ui/page";
import { SeverityBadge, Badge } from "@/components/ui/badge-tone";
import { api, type RecommendationApiItem } from "@/api/client";

export const Route = createFileRoute("/recommendations")({
  head: () => ({
    meta: [
      { title: "Recommendations — CyberLab Sentinel" },
      {
        name: "description",
        content: "Prioritized security improvements for the lab environment.",
      },
    ],
  }),
  component: RecommendationsPage,
});

type Rec = {
  id: string;
  priority: "critical" | "high" | "medium" | "low";
  issue: string;
  reason: string;
  fix: string;
  area: string;
  affects: string;
};

function normalizePriority(value: string): Rec["priority"] {
  return value === "critical" || value === "high" || value === "medium" || value === "low"
    ? value
    : "low";
}

function normalizeRecommendation(item: RecommendationApiItem, index: number): Rec {
  return {
    id: String(item.id ?? `R-${index + 1}`),
    priority: normalizePriority(item.priority),
    area: item.area ?? item.category ?? "General",
    affects: item.affects ?? "Lab environment",
    issue: item.issue ?? item.title,
    reason:
      item.reason ??
      item.description ??
      "This item was raised by the backend recommendation engine.",
    fix:
      item.fix ??
      item.description ??
      "Review the finding and apply the relevant hardening control.",
  };
}

function RecommendationsPage() {
  const { data, isError, isLoading } = useQuery({
    queryKey: ["recommendations"],
    queryFn: api.recommendations,
  });
  const recs = data?.items?.map(normalizeRecommendation) ?? [];
  const byPriority = (p: Rec["priority"]) => recs.filter((r) => r.priority === p);
  const groups = [
    { key: "critical" as const, label: "Critical priority", desc: "Address immediately" },
    { key: "high" as const, label: "High priority", desc: "Address within 48 hours" },
    { key: "medium" as const, label: "Medium priority", desc: "Address this week" },
    { key: "low" as const, label: "Low priority", desc: "Address at next maintenance" },
  ];

  return (
    <div>
      <PageHeader
        eyebrow="Improvement plan"
        title="Recommendations"
        description="Actionable improvements grouped by priority. Each item explains the issue, why it matters, and a concrete fix."
      />

      <div className="container-page py-6 space-y-6">
        {(isLoading || isError) && (
          <div className="rounded-md border border-border bg-surface px-4 py-3 text-xs text-muted-foreground">
            {isLoading
              ? "Loading backend recommendations…"
              : "Backend recommendations unavailable."}
          </div>
        )}
        {!isLoading && !isError && recs.length === 0 && (
          <div className="rounded-md border border-border bg-surface px-5 py-10 text-center text-sm text-muted-foreground">
            No recommendations exist yet. Run log analysis or audits to generate findings.
          </div>
        )}
        {groups.map((g) => {
          const items = byPriority(g.key);
          if (!items.length) return null;
          return (
            <Section
              key={g.key}
              title={g.label}
              description={g.desc}
              action={
                <span className="text-xs text-muted-foreground">
                  {items.length} item{items.length > 1 ? "s" : ""}
                </span>
              }
            >
              <ul className="divide-y divide-border">
                {items.map((r) => (
                  <li key={r.id} className="px-5 py-4">
                    <div className="flex items-center gap-2 flex-wrap mb-1.5">
                      <SeverityBadge severity={r.priority} />
                      <Badge>{r.area}</Badge>
                      <span className="font-mono text-xs text-muted-foreground">{r.id}</span>
                      <span className="text-xs text-muted-foreground">· affects {r.affects}</span>
                    </div>
                    <h3 className="text-sm font-semibold text-foreground">{r.issue}</h3>
                    <p className="mt-1 text-sm text-muted-foreground">
                      <span className="font-medium text-foreground">Why: </span>
                      {r.reason}
                    </p>
                    <p className="mt-1 text-sm text-muted-foreground">
                      <span className="font-medium text-foreground">Fix: </span>
                      {r.fix}
                    </p>
                  </li>
                ))}
              </ul>
            </Section>
          );
        })}
      </div>
    </div>
  );
}
