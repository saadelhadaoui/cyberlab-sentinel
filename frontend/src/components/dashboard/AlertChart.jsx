export default function AlertChart() {
  return (
    <div className="chart-placeholder">
      <h3>Alerts over time</h3>
      <div className="bar-row">
        {[40, 70, 48, 88, 62, 36, 74].map((height, index) => (
          <span key={index} style={{ height: `${height}%` }} />
        ))}
      </div>
    </div>
  );
}
