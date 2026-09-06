const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
const API_PREFIX = `/${(import.meta.env.VITE_API_PREFIX ?? "api/v1").replace(/^\/+|\/+$/g, "")}`;
const ACCESS_TOKEN_KEY = "cyberlab-sentinel.access-token";
const REFRESH_TOKEN_KEY = "cyberlab-sentinel.refresh-token";
const AUTH_CHANGE_EVENT = "cyberlab-sentinel.auth-change";

type JsonBody = Record<string, unknown>;
type RequestOptions = Omit<RequestInit, "body"> & {
  body?: BodyInit | JsonBody | null;
  authenticated?: boolean;
};

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  let body = options.body;
  const authenticated = options.authenticated ?? true;

  if (authenticated) {
    const accessToken = getAccessToken();
    if (accessToken) {
      headers.set("Authorization", `Bearer ${accessToken}`);
    }
  }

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
    if (response.status === 401 && authenticated) {
      clearAuthTokens();
    }
    throw new Error(message || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}

function getAccessToken(): string | null {
  return typeof window === "undefined" ? null : window.localStorage.getItem(ACCESS_TOKEN_KEY);
}

function setAuthTokens(tokens: AuthTokens): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
  window.localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
  window.dispatchEvent(new Event(AUTH_CHANGE_EVENT));
}

function clearAuthTokens(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(ACCESS_TOKEN_KEY);
  window.localStorage.removeItem(REFRESH_TOKEN_KEY);
  window.dispatchEvent(new Event(AUTH_CHANGE_EVENT));
}

export const authSession = {
  subscribe(listener: () => void) {
    if (typeof window === "undefined") return () => undefined;
    window.addEventListener(AUTH_CHANGE_EVENT, listener);
    window.addEventListener("storage", listener);
    return () => {
      window.removeEventListener(AUTH_CHANGE_EVENT, listener);
      window.removeEventListener("storage", listener);
    };
  },
  getSnapshot: () => Boolean(getAccessToken()),
  getServerSnapshot: () => false,
};

export type AuthTokens = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

export type CurrentUser = {
  id: number;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
};

export type HealthResponse = {
  status: string;
  service: string;
  version: string;
  environment: string;
};

export type DashboardSummary = {
  machines: number;
  open_alerts: number;
  critical_alerts: number;
  average_security_score: number;
  score_source: string;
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
  connectivity_status?: string;
  last_check?: string | null;
  risk?: string;
  location?: string;
};

export type MachineCreate = {
  hostname: string;
  ip_address: string;
  operating_system: string;
  owner?: string;
  status?: string;
};

export type AlertApiItem = {
  id?: number | string;
  rule_id?: string;
  title: string;
  severity: string;
  source_ip?: string | null;
  source?: string;
  machine?: string;
  host?: string;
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
  machine_id?: number | null;
};

export type EventApiItem = {
  id: number;
  machine_id?: number | null;
  source_type: string;
  event_type: string;
  severity: string;
  source_ip?: string | null;
  destination_ip?: string | null;
  hostname?: string | null;
  username?: string | null;
  raw_message: string;
  data?: Record<string, unknown>;
  occurred_at: string;
};

export type ResponseActionApiItem = {
  id: number;
  alert_id?: number | null;
  machine_id: number;
  action_type: string;
  target: string;
  reason: string;
  status: string;
  requested_by: string;
  reviewed_by?: string | null;
  result?: string | null;
  created_at: string;
  reviewed_at?: string | null;
  completed_at?: string | null;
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

export type GeneratedReport = ReportApiItem & {
  summary: string;
  file_path: string;
  generated_by: string;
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
  grade?: string;
  present_headers: string[];
  weak_headers?: string[];
  missing_headers: string[];
  findings?: Array<{
    header: string;
    status: "ok" | "weak" | "missing";
    note: string;
    value?: string | null;
  }>;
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
  health: () => request<HealthResponse>("/health", { authenticated: false }),
  login: async (username: string, password: string) => {
    const tokens = await request<AuthTokens>(`${API_PREFIX}/auth/login`, {
      method: "POST",
      body: { username, password },
      authenticated: false,
    });
    setAuthTokens(tokens);
    return tokens;
  },
  logout: clearAuthTokens,
  isAuthenticated: authSession.getSnapshot,
  me: () => request<CurrentUser>(`${API_PREFIX}/auth/me`),
  dashboard: () => request<DashboardSummary>(`${API_PREFIX}/dashboard/`),
  machines: () => request<ApiList<MachineApiItem>>(`${API_PREFIX}/machines/`),
  createMachine: (machine: MachineCreate) =>
    request<MachineApiItem>(`${API_PREFIX}/machines/`, { method: "POST", body: machine }),
  deleteMachine: (machineId: string | number) =>
    request<{ message: string; id: number; hostname: string }>(
      `${API_PREFIX}/machines/${machineId}`,
      { method: "DELETE" },
    ),
  alerts: () => request<ApiList<AlertApiItem>>(`${API_PREFIX}/alerts/`),
  resolveAlert: (alertId: string | number) =>
    request<AlertApiItem>(`${API_PREFIX}/alerts/${alertId}`, {
      method: "PATCH",
      body: { is_resolved: true },
    }),
  recommendations: () => request<ApiList<RecommendationApiItem>>(`${API_PREFIX}/recommendations/`),
  reports: () => request<ApiList<ReportApiItem>>(`${API_PREFIX}/reports/`),
  generateReport: (title?: string) =>
    request<GeneratedReport>(`${API_PREFIX}/reports/generate`, {
      method: "POST",
      body: { title: title || null, scope: "all" },
    }),
  reportHtml: (reportId: string | number) =>
    request<{ html: string }>(`${API_PREFIX}/reports/${reportId}/html`),
  linuxAuditStatus: () =>
    request<{ message?: string; checks: string[] }>(`${API_PREFIX}/linux-audits/`),
  analyzeLogs: (content: string) =>
    request<LogAnalysisResponse>(`${API_PREFIX}/logs/analyze`, {
      method: "POST",
      body: { content },
    }),
  auditHeaders: (headers: Record<string, string>) =>
    request<HeaderAuditResponse>(`${API_PREFIX}/web-audits/headers`, {
      method: "POST",
      body: { headers },
    }),
  scanWebUrl: (targetUrl: string) =>
    request<HeaderAuditResponse>(`${API_PREFIX}/web-audits/scan`, {
      method: "POST",
      body: { target_url: targetUrl },
    }),
  analyzeLinuxEvidence: (machine: string, evidence: string) =>
    request<LinuxAuditResponse>(`${API_PREFIX}/linux-audits/analyze`, {
      method: "POST",
      body: { machine, evidence },
    }),
  importCisReport: (report: Record<string, unknown>) =>
    request<LinuxAuditResponse>(`${API_PREFIX}/linux-audits/import`, {
      method: "POST",
      body: report,
    }),
  events: (filters?: { sourceType?: string; eventType?: string }) => {
    const params = new URLSearchParams({ limit: "200" });
    if (filters?.sourceType) params.set("source_type", filters.sourceType);
    if (filters?.eventType) params.set("event_type", filters.eventType);
    return request<ApiList<EventApiItem>>(`${API_PREFIX}/events/?${params}`);
  },
  responseActions: () => request<ApiList<ResponseActionApiItem>>(`${API_PREFIX}/response-actions/`),
  proposeResponseAction: (proposal: {
    machine_id: number;
    alert_id?: number;
    action_type: "block_ip";
    target: string;
    reason: string;
  }) =>
    request<ResponseActionApiItem>(`${API_PREFIX}/response-actions/`, {
      method: "POST",
      body: proposal,
    }),
  decideResponseAction: (actionId: number, approved: boolean) =>
    request<ResponseActionApiItem>(`${API_PREFIX}/response-actions/${actionId}/decision`, {
      method: "PATCH",
      body: { approved },
    }),
  streamAlerts: async (
    onAlert: (alert: AlertApiItem) => void,
    signal: AbortSignal,
    onOpen?: () => void,
  ) => {
    const headers = new Headers({ Accept: "text/event-stream" });
    const token = getAccessToken();
    if (token) headers.set("Authorization", `Bearer ${token}`);
    const response = await fetch(`${API_BASE_URL}${API_PREFIX}/alerts/stream`, {
      headers,
      signal,
    });
    if (!response.ok || !response.body) {
      throw new Error(`Alert stream failed with ${response.status}`);
    }
    onOpen?.();
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (!signal.aborted) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
      let boundary = buffer.indexOf("\n\n");
      while (boundary >= 0) {
        const block = buffer.slice(0, boundary);
        buffer = buffer.slice(boundary + 2);
        const data = block
          .split("\n")
          .filter((line) => line.startsWith("data:"))
          .map((line) => line.slice(5).trim())
          .join("\n");
        if (data) onAlert(JSON.parse(data) as AlertApiItem);
        boundary = buffer.indexOf("\n\n");
      }
    }
  },
};

export { API_BASE_URL, API_PREFIX };
