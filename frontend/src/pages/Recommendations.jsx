const recommendations = [
  "Enable SSH rate limiting on lab hosts.",
  "Add Content-Security-Policy on internal web tools.",
  "Review privileged Linux accounts monthly.",
];

export default function Recommendations() {
  return (
    <div className="panel">
      <h2>Recommendations</h2>
      <ul className="compact-list">
        {recommendations.map((item) => (
          <li key={item}>
            <span>{item}</span>
            <strong>Open</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
