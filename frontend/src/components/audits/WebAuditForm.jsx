import Button from "../common/Button.jsx";
import Input from "../common/Input.jsx";

export default function WebAuditForm() {
  return (
    <form className="stacked-form">
      <Input label="Target URL" placeholder="https://lab.example.local" />
      <Button>Run header audit</Button>
    </form>
  );
}
