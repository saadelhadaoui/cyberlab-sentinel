import {
  AlertTriangle,
  BarChart3,
  FileText,
  Globe,
  Lightbulb,
  LockKeyhole,
  Monitor,
  ScrollText,
  Settings,
  ShieldCheck,
} from "lucide-react";

const items = [
  { id: "dashboard", label: "Dashboard", icon: BarChart3 },
  { id: "machines", label: "Machines", icon: Monitor },
  { id: "alerts", label: "Alerts", icon: AlertTriangle },
  { id: "logs", label: "Log Analysis", icon: ScrollText },
  { id: "webAudit", label: "Web Audit", icon: Globe },
  { id: "linuxAudit", label: "Linux Audit", icon: LockKeyhole },
  { id: "recommendations", label: "Recommendations", icon: Lightbulb },
  { id: "reports", label: "Reports", icon: FileText },
  { id: "settings", label: "Settings", icon: Settings },
];

export default function Sidebar({ activePage, onNavigate }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <ShieldCheck size={28} />
        <div>
          <strong>CyberLab Sentinel</strong>
          <span>Lab security console</span>
        </div>
      </div>
      <nav>
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              className={activePage === item.id ? "nav-item active" : "nav-item"}
              onClick={() => onNavigate(item.id)}
              type="button"
              title={item.label}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
}
