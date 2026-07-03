export function severityColor(severity) {
  return {
    low: "#2f855a",
    medium: "#b7791f",
    high: "#c53030",
    critical: "#742a2a",
  }[severity] || "#4a5568";
}
