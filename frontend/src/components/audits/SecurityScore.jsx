export default function SecurityScore({ score }) {
  return (
    <div className="score">
      <div className="score-ring" style={{ "--score": `${score}%` }}>
        <span>{score}</span>
      </div>
      <p>Security score</p>
    </div>
  );
}
