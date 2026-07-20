import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate } from "@tanstack/react-router";
import { useSyncExternalStore } from "react";

import { api, authSession } from "@/api/client";
import { Btn } from "@/components/ui/page";

const navItems = [
  { to: "/", label: "Overview" },
  { to: "/machines", label: "Machines" },
  { to: "/alerts", label: "Alerts" },
  { to: "/events", label: "Events" },
  { to: "/log-analysis", label: "Log Analysis" },
  { to: "/web-audit", label: "Web Audit" },
  { to: "/linux-audit", label: "Linux Audit" },
  { to: "/recommendations", label: "Recommendations" },
  { to: "/response-actions", label: "Actions" },
  { to: "/reports", label: "Reports" },
  { to: "/settings", label: "Settings" },
] as const;

export function AppHeader() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const authenticated = useSyncExternalStore(
    authSession.subscribe,
    authSession.getSnapshot,
    authSession.getServerSnapshot,
  );
  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: api.health,
    refetchInterval: 30000,
  });
  const userQuery = useQuery({
    queryKey: ["current-user"],
    queryFn: api.me,
    enabled: authenticated,
    retry: false,
  });
  const apiOnline = healthQuery.data?.status === "healthy";

  async function signOut() {
    api.logout();
    queryClient.clear();
    await navigate({ to: "/login" });
  }

  return (
    <header className="border-b border-border bg-surface">
      <div className="container-page flex items-center justify-between gap-6 py-3">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="grid h-10 w-10 place-items-center overflow-hidden rounded-md border border-border bg-background">
            <img
              src="/cyberlab-sentinel-logo.png"
              alt="CyberLab Sentinel"
              className="h-full w-full object-cover"
            />
          </div>
          <div className="flex flex-col leading-tight">
            <span className="text-[15px] font-semibold text-foreground">CyberLab Sentinel</span>
            <span className="hidden sm:block text-[11px] text-muted-foreground">
              Defensive supervision for computer labs
            </span>
          </div>
        </Link>

        <div className="flex items-center gap-2">
          <div className="hidden md:flex items-center gap-2 rounded-full border border-border bg-surface-muted px-3 py-1.5 text-xs">
            <span className="relative flex h-2 w-2">
              {apiOnline && (
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-60" />
              )}
              <span
                className={`relative inline-flex h-2 w-2 rounded-full ${apiOnline ? "bg-success" : "bg-muted-foreground"}`}
              />
            </span>
            <span className="text-muted-foreground">
              {healthQuery.isLoading
                ? "Checking API"
                : apiOnline
                  ? "API online"
                  : "API unavailable"}
            </span>
          </div>
          {userQuery.data && (
            <span className="hidden text-xs text-muted-foreground sm:inline">
              {userQuery.data.username}
            </span>
          )}
          {authenticated ? (
            <Btn variant="outline" size="sm" onClick={signOut}>
              Sign out
            </Btn>
          ) : (
            <Link to="/login">
              <Btn size="sm">Sign in</Btn>
            </Link>
          )}
        </div>
      </div>

      {authenticated && (
        <nav className="border-t border-border">
          <div className="container-page">
            <ul className="flex items-center gap-1 overflow-x-auto -mx-1 px-1 scrollbar-none">
              {navItems.map((item) => (
                <li key={item.to} className="shrink-0">
                  <Link
                    to={item.to}
                    activeOptions={{ exact: item.to === "/" }}
                    className="group relative inline-flex items-center px-3 py-3 text-sm text-muted-foreground hover:text-foreground transition-colors data-[status=active]:text-primary data-[status=active]:font-medium"
                  >
                    <span>{item.label}</span>
                    <span className="pointer-events-none absolute inset-x-2 -bottom-px h-0.5 rounded-full bg-primary opacity-0 group-data-[status=active]:opacity-100" />
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </nav>
      )}
    </header>
  );
}

export function AppFooter() {
  return (
    <footer className="border-t border-border bg-surface-muted mt-16">
      <div className="container-page py-6 text-xs text-muted-foreground">
        <span>© {new Date().getFullYear()} CyberLab Sentinel — Internal supervision platform</span>
      </div>
    </footer>
  );
}
