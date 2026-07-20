import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { Check, X } from "lucide-react";

import { api } from "@/api/client";
import { Badge } from "@/components/ui/badge-tone";
import { Btn, PageHeader } from "@/components/ui/page";

export const Route = createFileRoute("/response-actions")({
  head: () => ({ meta: [{ title: "Response actions — CyberLab Sentinel" }] }),
  component: ResponseActionsPage,
});

function tone(status: string): "warning" | "success" | "danger" | "info" {
  if (status === "approved") return "info";
  if (status === "completed") return "success";
  if (status === "rejected" || status === "failed") return "danger";
  return "warning";
}

function ResponseActionsPage() {
  const queryClient = useQueryClient();
  const userQuery = useQuery({ queryKey: ["current-user"], queryFn: api.me });
  const actionsQuery = useQuery({
    queryKey: ["response-actions"],
    queryFn: api.responseActions,
    refetchInterval: 10000,
  });
  const decision = useMutation({
    mutationFn: ({ id, approved }: { id: number; approved: boolean }) =>
      api.decideResponseAction(id, approved),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["response-actions"] }),
  });
  const isAdmin = userQuery.data?.role === "admin";
  const actions = actionsQuery.data?.items ?? [];

  return (
    <div>
      <PageHeader
        eyebrow="Controlled response"
        title="Response actions"
        description="Every firewall action requires an analyst request and explicit administrator approval."
      />
      <div className="container-page py-6">
        <div className="surface-panel overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-surface-muted text-left text-xs uppercase text-muted-foreground">
                <th className="px-4 py-2.5">Action</th>
                <th className="px-4 py-2.5">Target</th>
                <th className="px-4 py-2.5">Reason</th>
                <th className="px-4 py-2.5">Requested by</th>
                <th className="px-4 py-2.5">Status</th>
                <th className="px-4 py-2.5">Review</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {actions.map((action) => (
                <tr key={action.id}>
                  <td className="px-4 py-3 font-mono text-xs">{action.action_type}</td>
                  <td className="px-4 py-3 font-mono">{action.target}</td>
                  <td className="max-w-md px-4 py-3 text-muted-foreground">{action.reason}</td>
                  <td className="px-4 py-3">{action.requested_by}</td>
                  <td className="px-4 py-3">
                    <Badge tone={tone(action.status)}>{action.status}</Badge>
                    {action.result && (
                      <div className="mt-1 max-w-xs text-xs text-muted-foreground">
                        {action.result}
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {isAdmin && action.status === "pending" ? (
                      <div className="flex gap-2">
                        <Btn
                          size="sm"
                          onClick={() => decision.mutate({ id: action.id, approved: true })}
                        >
                          <Check className="h-4 w-4" /> Approve
                        </Btn>
                        <Btn
                          size="sm"
                          variant="outline"
                          onClick={() => decision.mutate({ id: action.id, approved: false })}
                        >
                          <X className="h-4 w-4" /> Reject
                        </Btn>
                      </div>
                    ) : (
                      <span className="text-xs text-muted-foreground">
                        {action.reviewed_by ?? (isAdmin ? "Awaiting review" : "Admin only")}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
              {!actions.length && (
                <tr>
                  <td colSpan={6} className="px-4 py-10 text-center text-muted-foreground">
                    {actionsQuery.isLoading ? "Loading actions…" : "No response actions proposed."}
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
