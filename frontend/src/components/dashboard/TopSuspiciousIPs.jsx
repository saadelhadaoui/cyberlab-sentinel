const ips = [
  { ip: "203.0.113.14", attempts: 18 },
  { ip: "198.51.100.8", attempts: 11 },
  { ip: "192.0.2.41", attempts: 7 },
];

export default function TopSuspiciousIPs() {
  return (
    <div className="panel">
      <h3>Top suspicious IPs</h3>
      <ul className="compact-list">
        {ips.map((item) => (
          <li key={item.ip}>
            <span>{item.ip}</span>
            <strong>{item.attempts} attempts</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
