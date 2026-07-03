export default function SeverityChart() {
  return (
    <div className="chart-placeholder">
      <h3>Severity split</h3>
      <div className="severity-bars">
        <span className="low" style={{ width: "30%" }}>Low</span>
        <span className="medium" style={{ width: "25%" }}>Medium</span>
        <span className="high" style={{ width: "30%" }}>High</span>
        <span className="critical" style={{ width: "15%" }}>Critical</span>
      </div>
    </div>
  );
}
