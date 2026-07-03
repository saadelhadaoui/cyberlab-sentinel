import SecurityScore from "./SecurityScore.jsx";

export default function LinuxAuditResult() {
  return (
    <div className="panel">
      <h3>Linux hardening result</h3>
      <SecurityScore score={80} />
      <ul className="compact-list">
        <li><span>Firewall</span><strong>Enabled</strong></li>
        <li><span>Root SSH login</span><strong>Review</strong></li>
        <li><span>Security updates</span><strong>Pending</strong></li>
      </ul>
    </div>
  );
}
