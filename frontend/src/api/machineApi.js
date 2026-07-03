import { apiRequest } from "./apiClient.js";

export const fetchMachines = () => apiRequest("/machines");
