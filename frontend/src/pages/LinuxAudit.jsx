import LinuxAuditResult from "../components/audits/LinuxAuditResult.jsx";

export default function LinuxAudit() {
  return (
    <div className="two-column">
      <div className="panel">
        <h2>Linux hardening audit</h2>
        <p>Review SSH configuration, firewall status, updates, services, and privileged accounts.</p>
      </div>
      <LinuxAuditResult />
    </div>
  );
}
