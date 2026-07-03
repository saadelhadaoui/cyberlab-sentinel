import AlertChart from "../components/dashboard/AlertChart.jsx";
import RecentAlerts from "../components/dashboard/RecentAlerts.jsx";
import SeverityChart from "../components/dashboard/SeverityChart.jsx";
import StatCard from "../components/dashboard/StatCard.jsx";
import TopSuspiciousIPs from "../components/dashboard/TopSuspiciousIPs.jsx";

export default function Dashboard() {
  return (
    <div className="page-grid">
      <div className="stats-grid">
        <StatCard label="Machines" value="24" tone="teal" />
        <StatCard label="Open alerts" value="7" tone="amber" />
        <StatCard label="Critical" value="2" tone="red" />
        <StatCard label="Avg. score" value="78" tone="green" />
      </div>
      <div className="dashboard-grid">
        <AlertChart />
        <SeverityChart />
        <TopSuspiciousIPs />
        <RecentAlerts />
      </div>
    </div>
  );
}
