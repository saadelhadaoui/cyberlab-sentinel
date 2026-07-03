import SeverityBadge from "./SeverityBadge.jsx";

const rows = [
  { id: 1, title: "Possible SSH brute-force activity", source: "203.0.113.14", severity: "high" },
  { id: 2, title: "Invalid user enumeration", source: "198.51.100.8", severity: "medium" },
  { id: 3, title: "Missing HSTS header", source: "web-lab.local", severity: "medium" },
];

export default function AlertTable() {
  return (
    <table className="data-table">
      <thead>
        <tr>
          <th>Alert</th>
          <th>Source</th>
          <th>Severity</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.title}</td>
            <td>{row.source}</td>
            <td><SeverityBadge severity={row.severity} /></td>
            <td>Open</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
