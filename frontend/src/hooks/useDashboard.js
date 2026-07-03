export function useDashboard() {
  return {
    metrics: {
      machines: 24,
      openAlerts: 7,
      criticalAlerts: 2,
      averageScore: 78,
    },
    loading: false,
  };
}
