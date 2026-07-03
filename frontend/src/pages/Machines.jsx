const machines = [
  { hostname: "lab-pc-01", ip: "192.168.10.21", os: "Ubuntu 24.04", status: "Active" },
  { hostname: "lab-pc-02", ip: "192.168.10.22", os: "Debian 12", status: "Active" },
  { hostname: "web-lab", ip: "192.168.10.50", os: "Ubuntu Server", status: "Audit due" },
];

export default function Machines() {
  return (
    <div className="panel">
      <h2>Machines</h2>
      <table className="data-table">
        <thead>
          <tr>
            <th>Hostname</th>
            <th>IP address</th>
            <th>Operating system</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {machines.map((machine) => (
            <tr key={machine.hostname}>
              <td>{machine.hostname}</td>
              <td>{machine.ip}</td>
              <td>{machine.os}</td>
              <td>{machine.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
