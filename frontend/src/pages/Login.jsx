import Button from "../components/common/Button.jsx";
import Input from "../components/common/Input.jsx";

export default function Login({ onLogin }) {
  return (
    <main className="login-page">
      <section className="login-panel">
        <h1>CyberLab Sentinel</h1>
        <p>Authorized lab supervision access</p>
        <Input label="Username" placeholder="admin" />
        <Input label="Password" placeholder="password" type="password" />
        <Button onClick={onLogin}>Sign in</Button>
      </section>
    </main>
  );
}
