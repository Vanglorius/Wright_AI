/**
 * CreatorPulse API client for the frontend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("cp_token");
}

async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `API error: ${res.status}`);
  }

  return res.json();
}

// Auth
export async function getGoogleLoginUrl(): Promise<{ authorization_url: string }> {
  return apiFetch("/api/auth/google/login");
}

export async function getCurrentUser() {
  return apiFetch<{
    id: string;
    email: string;
    name: string | null;
    youtube_channel_id: string | null;
    youtube_channel_title: string | null;
    subscription_tier: string;
    youtube_connected: boolean;
  }>("/api/auth/me");
}

// Analysis
export async function createAnalysisJob() {
  return apiFetch<{
    id: string;
    status: string;
    current_module: number;
    created_at: string;
  }>("/api/analysis/jobs", { method: "POST", body: JSON.stringify({}) });
}

export async function getAnalysisJob(jobId: string) {
  return apiFetch<{
    id: string;
    status: string;
    current_module: number;
    error_message: string | null;
    started_at: string | null;
    completed_at: string | null;
  }>(`/api/analysis/jobs/${jobId}`);
}

export async function getAnalysisReport(jobId: string) {
  return apiFetch<Record<string, unknown>>(`/api/analysis/jobs/${jobId}/report`);
}

export async function listJobs() {
  return apiFetch<
    Array<{
      id: string;
      status: string;
      current_module: number;
      created_at: string;
      completed_at: string | null;
    }>
  >("/api/analysis/jobs");
}

export async function listReports() {
  return apiFetch<
    Array<{
      id: string;
      job_id: string;
      report_data: Record<string, unknown>;
      created_at: string;
    }>
  >("/api/analysis/reports");
}

// Billing
export async function createCheckout(tier: string) {
  return apiFetch<{ checkout_url: string }>(`/api/billing/checkout?tier=${tier}`, {
    method: "POST",
  });
}

export async function createBillingPortal() {
  return apiFetch<{ portal_url: string }>("/api/billing/portal", { method: "POST" });
}
