import { apiRequest } from "./apiClient.js";

export const fetchDashboard = () => apiRequest("/dashboard");
