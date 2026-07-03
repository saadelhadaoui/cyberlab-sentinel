import AlertDetails from "../components/alerts/AlertDetails.jsx";
import AlertTable from "../components/alerts/AlertTable.jsx";

export default function Alerts() {
  return (
    <div className="two-column">
      <div className="panel">
        <h2>Alerts</h2>
        <AlertTable />
      </div>
      <AlertDetails />
    </div>
  );
}
