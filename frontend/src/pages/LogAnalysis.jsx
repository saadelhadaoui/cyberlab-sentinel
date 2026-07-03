export default function LogAnalysis() {
  return (
    <div className="panel">
      <h2>SSH log analysis</h2>
      <textarea
        className="log-input"
        defaultValue={"Jan 1 lab sshd[101]: Failed password for root from 203.0.113.14 port 22 ssh2"}
      />
      <div className="analysis-preview">
        <strong>Detected:</strong> failed password event from 203.0.113.14
      </div>
    </div>
  );
}
