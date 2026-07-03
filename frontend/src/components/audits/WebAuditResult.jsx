import SecurityScore from "./SecurityScore.jsx";

export default function WebAuditResult() {
  return (
    <div className="panel">
      <h3>Web audit result</h3>
      <SecurityScore score={72} />
      <p>Missing headers: Content-Security-Policy, Referrer-Policy</p>
    </div>
  );
}
