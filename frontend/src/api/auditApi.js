import { apiRequest } from "./apiClient.js";

export const auditHeaders = (headers) =>
  apiRequest("/web-audits/headers", {
    method: "POST",
    body: JSON.stringify({ headers }),
  });

export const fetchLinuxAuditStatus = () => apiRequest("/linux-audits");
