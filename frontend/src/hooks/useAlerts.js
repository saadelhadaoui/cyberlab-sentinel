export function useAlerts() {
  return {
    alerts: [
      { id: 1, title: "Repeated SSH failures", severity: "high" },
      { id: 2, title: "Missing security header", severity: "medium" },
    ],
    loading: false,
  };
}
