import { apiRequest } from "./apiClient.js";

export const fetchAlerts = () => apiRequest("/alerts");
