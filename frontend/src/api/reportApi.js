import { apiRequest } from "./apiClient.js";

export const fetchReports = () => apiRequest("/reports");
