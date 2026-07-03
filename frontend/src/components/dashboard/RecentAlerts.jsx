import SeverityBadge from "../alerts/SeverityBadge.jsx";

const alerts = [
  { id: 1, title: "Repeated SSH failures", severity: "high" },
  { id: 2, title: "Missing CSP header", severity: "medium" },
  { id: 3, title: "Firewall check pending", severity: "low" },
];

export default function RecentAlerts() {
  return (
    <div className="panel">
      <h3>Recent alerts</h3>
      <ul className="compact-list">
        {alerts.map((alert) => (
          <li key={alert.id}>
            <span>{alert.title}</span>
            <SeverityBadge severity={alert.severity} />
          </li>
        ))}
      </ul>
    </div>
  );
}
