import Button from "../common/Button.jsx";

export default function Navbar() {
  return (
    <header className="navbar">
      <div>
        <p className="eyebrow">Authorized defensive monitoring</p>
        <h1>CyberLab Sentinel</h1>
      </div>
      <Button>Export report</Button>
    </header>
  );
}
