import { useState, type FormEvent } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";

import { api } from "@/api/client";
import { Btn, PageHeader, Section } from "@/components/ui/page";

export const Route = createFileRoute("/login")({
  head: () => ({
    meta: [
      { title: "Sign in — CyberLab Sentinel" },
      { name: "description", content: "Sign in to the CyberLab Sentinel control room." },
    ],
  }),
  component: LoginPage,
});

function LoginPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await api.login(username, password);
      const user = await api.me();
      queryClient.setQueryData(["current-user"], user);
      await navigate({ to: "/" });
    } catch {
      api.logout();
      setError("Sign-in failed. Check your credentials and backend connection.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      <PageHeader
        eyebrow="Authentication"
        title="Sign in"
        description="Use the administrator or analyst account configured for this deployment."
      />
      <div className="container-page py-8">
        <Section title="Account access" className="mx-auto max-w-md">
          <form className="space-y-4 p-5" onSubmit={handleSubmit}>
            <Field
              label="Username"
              value={username}
              onChange={setUsername}
              autoComplete="username"
            />
            <Field
              label="Password"
              type="password"
              value={password}
              onChange={setPassword}
              autoComplete="current-password"
            />
            {error && <p className="text-sm text-destructive">{error}</p>}
            <Btn className="w-full" disabled={submitting || !username || !password}>
              {submitting ? "Signing in…" : "Sign in"}
            </Btn>
          </form>
        </Section>
      </div>
    </div>
  );
}

function Field({
  label,
  type = "text",
  value,
  onChange,
  autoComplete,
}: {
  label: string;
  type?: string;
  value: string;
  onChange: (value: string) => void;
  autoComplete: string;
}) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block text-xs text-muted-foreground">{label}</span>
      <input
        required
        type={type}
        value={value}
        autoComplete={autoComplete}
        onChange={(event) => onChange(event.target.value)}
        className="h-10 w-full rounded-md border border-border bg-surface px-3 focus:outline-none focus:ring-2 focus:ring-ring"
      />
    </label>
  );
}
