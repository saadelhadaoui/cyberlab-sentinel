import { Link } from "@tanstack/react-router";

const navItems = [
  { to: "/", label: "Overview" },
  { to: "/machines", label: "Machines" },
  { to: "/alerts", label: "Alerts" },
  { to: "/log-analysis", label: "Log Analysis" },
  { to: "/web-audit", label: "Web Audit" },
  { to: "/linux-audit", label: "Linux Audit" },
  { to: "/recommendations", label: "Recommendations" },
  { to: "/reports", label: "Reports" },
  { to: "/settings", label: "Settings" },
] as const;

export function AppHeader() {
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

        <div className="flex items-center gap-3">
          <div className="hidden md:flex items-center gap-2 rounded-full border border-border bg-surface-muted px-3 py-1.5 text-xs">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-60" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-success" />
            </span>
            <span className="text-muted-foreground">Monitoring active</span>
          </div>
        </div>
      </div>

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
    </header>
  );
}

export function AppFooter() {
  return (
    <footer className="border-t border-border bg-surface-muted mt-16">
      <div className="container-page py-6 text-xs text-muted-foreground flex flex-wrap items-center justify-between gap-2">
        <span>© {new Date().getFullYear()} CyberLab Sentinel — Internal supervision platform</span>
        <span className="font-mono">v1.0 · lab-node-01</span>
      </div>
    </footer>
  );
}
