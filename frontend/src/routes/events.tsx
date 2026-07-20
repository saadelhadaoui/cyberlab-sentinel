import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";

import { api } from "@/api/client";
import { Badge, SeverityBadge } from "@/components/ui/badge-tone";
import { PageHeader, Section } from "@/components/ui/page";

export const Route = createFileRoute("/events")({
  head: () => ({ meta: [{ title: "Events — CyberLab Sentinel" }] }),
  component: EventsPage,
});

function eventSeverity(value: string): "critical" | "high" | "medium" | "low" | "info" {
  return value === "critical" ||
    value === "high" ||
    value === "medium" ||
    value === "low" ||
    value === "info"
    ? value
    : "info";
}

function EventsPage() {
  const [sourceType, setSourceType] = useState("");
  const [eventType, setEventType] = useState("");
  const query = useQuery({
    queryKey: ["events", sourceType, eventType],
    queryFn: () => api.events({ sourceType, eventType }),
    refetchInterval: 10000,
  });
  const events = query.data?.items ?? [];

  return (
    <div>
      <PageHeader
        eyebrow="Telemetry"
        title="Normalized events"
        description="Authentication and endpoint events submitted by authorized VM collectors."
      />
      <div className="container-page py-6 space-y-4">
        <Section title="Filters" description="The most recent 200 matching events are shown.">
          <div className="flex flex-wrap gap-3 p-4">
            <input
              value={sourceType}
              onChange={(event) => setSourceType(event.target.value)}
              placeholder="Source type, for example auth"
              className="h-9 min-w-64 rounded-md border border-border bg-surface px-3 text-sm"
            />
            <input
              value={eventType}
              onChange={(event) => setEventType(event.target.value)}
              placeholder="Event type, for example failed_password"
              className="h-9 min-w-72 rounded-md border border-border bg-surface px-3 text-sm"
            />
          </div>
        </Section>

        <div className="surface-panel overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-surface-muted text-left text-xs uppercase text-muted-foreground">
                <th className="px-4 py-2.5">Time</th>
                <th className="px-4 py-2.5">Type</th>
                <th className="px-4 py-2.5">Host</th>
                <th className="px-4 py-2.5">Source</th>
                <th className="px-4 py-2.5">Message</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {events.map((event) => (
                <tr key={event.id}>
                  <td className="whitespace-nowrap px-4 py-3 text-xs text-muted-foreground">
                    {new Date(event.occurred_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1">
                      <Badge>{event.source_type}</Badge>
                      <SeverityBadge severity={eventSeverity(event.severity)} />
                    </div>
                    <div className="mt-1 font-mono text-xs">{event.event_type}</div>
                  </td>
                  <td className="px-4 py-3 font-mono text-xs">{event.hostname ?? "—"}</td>
                  <td className="px-4 py-3 font-mono text-xs">
                    {event.source_ip ?? event.username ?? "—"}
                  </td>
                  <td className="max-w-xl px-4 py-3 font-mono text-xs text-muted-foreground">
                    {event.raw_message}
                  </td>
                </tr>
              ))}
              {!events.length && (
                <tr>
                  <td colSpan={5} className="px-4 py-10 text-center text-muted-foreground">
                    {query.isLoading
                      ? "Loading events…"
                      : query.isError
                        ? "Events could not be loaded."
                        : "No collector events have been received yet."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
