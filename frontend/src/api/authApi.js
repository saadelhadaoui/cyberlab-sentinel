import { apiRequest } from "./apiClient.js";

export const login = () => apiRequest("/auth/login", { method: "POST" });
