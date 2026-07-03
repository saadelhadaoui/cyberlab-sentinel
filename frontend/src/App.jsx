import { useState } from "react";

import Layout from "./components/layout/Layout.jsx";
import Alerts from "./pages/Alerts.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import LinuxAudit from "./pages/LinuxAudit.jsx";
import LogAnalysis from "./pages/LogAnalysis.jsx";
import Login from "./pages/Login.jsx";
import Machines from "./pages/Machines.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Reports from "./pages/Reports.jsx";
import Settings from "./pages/Settings.jsx";
import WebAudit from "./pages/WebAudit.jsx";

const pages = {
  dashboard: Dashboard,
  machines: Machines,
  alerts: Alerts,
  logs: LogAnalysis,
  webAudit: WebAudit,
  linuxAudit: LinuxAudit,
  recommendations: Recommendations,
  reports: Reports,
  settings: Settings,
};

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const Page = pages[activePage] ?? Dashboard;

  if (activePage === "login") {
    return <Login onLogin={() => setActivePage("dashboard")} />;
  }

  return (
    <Layout activePage={activePage} onNavigate={setActivePage}>
      <Page />
    </Layout>
  );
}
