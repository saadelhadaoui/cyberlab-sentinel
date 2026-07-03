import WebAuditForm from "../components/audits/WebAuditForm.jsx";
import WebAuditResult from "../components/audits/WebAuditResult.jsx";

export default function WebAudit() {
  return (
    <div className="two-column">
      <div className="panel">
        <h2>Web security audit</h2>
        <WebAuditForm />
      </div>
      <WebAuditResult />
    </div>
  );
}
