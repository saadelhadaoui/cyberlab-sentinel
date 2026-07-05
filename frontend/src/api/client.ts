const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

type RequestOptions = RequestInit & {
  body?: BodyInit | Record<string, unknown> | null;
};

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  let body = options.body;

  if (body && typeof body === "object" && !(body instanceof FormData) && !(body instanceof Blob)) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(body);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
    body: body as BodyInit | null | undefined,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export type DashboardSummary = {
  machines: number;
  open_alerts: number;
  critical_alerts: number;
  average_security_score: number;
  message?: string;
};

export type MachineApiItem = {
  id: number | string;
  hostname?: string;
  name?: string;
  ip_address?: string;
  ip?: string;
  os?: string;
  status?: string;
  last_check?: string;
  risk?: string;
  location?: string;
};

export type AlertApiItem = {
  id?: number | string;
  rule_id?: string;
  title: string;
  severity: string;
  source_ip?: string | null;
  source?: string;
  machine?: string;
  username?: string | null;
  description?: string;
  detail?: string;
  recommendation?: string;
  is_resolved?: boolean;
  status?: string;
  created_at?: string;
  timestamp?: string | null;
  event_count?: number;
  evidence?: string[];
};

export type RecommendationApiItem = {
  id?: number | string;
  category?: string;
  area?: string;
  priority: string;
  title: string;
  description?: string;
  issue?: string;
  reason?: string;
  fix?: string;
  affects?: string;
};

export type ReportApiItem = {
  id: number | string;
  title?: string;
  type?: string;
  status?: string;
  score?: number | null;
  size?: string;
  created_at?: string;
  date?: string;
};

export type LogEvent = {
  event_type: string;
  tags?: string[];
  timestamp?: string | null;
  host?: string | null;
  process?: string | null;
  pid?: string | null;
  source_ip?: string | null;
  username?: string | null;
  raw_message?: string;
  line_number?: number;
};

export type LogAlert = AlertApiItem & {
  rule_id: string;
  description: string;
  confidence?: string;
  attempts?: number;
};

export type LogAnalysisResponse = {
  events: LogEvent[];
  alerts: LogAlert[];
};

export type HeaderAuditResponse = {
  score: number;
  present_headers: string[];
  missing_headers: string[];
  status: "pass" | "needs_improvement" | string;
  target_url?: string;
  http_status?: number;
  final_url?: string;
  checked_headers?: string[];
};

export type LinuxAuditCheck = {
  id: string;
  label: string;
  status: "pass" | "fail" | "warn";
  note: string;
  evidence?: string | null;
};

export type LinuxAuditGroup = {
  title: string;
  checks: LinuxAuditCheck[];
};

export type LinuxAuditResponse = {
  id?: number;
  machine: string;
  score: number;
  groups: LinuxAuditGroup[];
  summary: {
    checks: number;
    passed: number;
    warnings: number;
    failed: number;
  };
};

export type ApiList<T> = {
  message?: string;
  items: T[];
};

export const api = {
  health: () => request<{ status: string }>("/health"),
  dashboard: () => request<DashboardSummary>("/api/dashboard/"),
  machines: () => request<ApiList<MachineApiItem>>("/api/machines/"),
  alerts: () => request<ApiList<AlertApiItem>>("/api/alerts/"),
  recommendations: () => request<ApiList<RecommendationApiItem>>("/api/recommendations/"),
  reports: () => request<ApiList<ReportApiItem>>("/api/reports/"),
  linuxAuditStatus: () => request<{ message?: string; checks: string[] }>("/api/linux-audits/"),
  analyzeLogs: (content: string) =>
    request<LogAnalysisResponse>("/api/logs/analyze", {
      method: "POST",
      body: { content },
    }),
  auditHeaders: (headers: Record<string, string>) =>
    request<HeaderAuditResponse>("/api/web-audits/headers", {
      method: "POST",
      body: { headers },
    }),
  scanWebUrl: (targetUrl: string) =>
    request<HeaderAuditResponse>("/api/web-audits/scan", {
      method: "POST",
      body: { target_url: targetUrl },
    }),
  analyzeLinuxEvidence: (machine: string, evidence: string) =>
    request<LinuxAuditResponse>("/api/linux-audits/analyze", {
      method: "POST",
      body: { machine, evidence },
    }),
};

export { API_BASE_URL };
