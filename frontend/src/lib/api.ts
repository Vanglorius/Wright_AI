const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiClient {
  private accessToken: string | null = null;
  private refreshToken: string | null = null;

  constructor() {
    if (typeof window !== "undefined") {
      this.accessToken = localStorage.getItem("access_token");
      this.refreshToken = localStorage.getItem("refresh_token");
    }
  }

  setTokens(access: string, refresh: string) {
    this.accessToken = access;
    this.refreshToken = refresh;
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", access);
      localStorage.setItem("refresh_token", refresh);
    }
  }

  clearTokens() {
    this.accessToken = null;
    this.refreshToken = null;
    if (typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
    }
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string>),
    };

    if (this.accessToken) {
      headers["Authorization"] = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });

    if (response.status === 401 && this.refreshToken) {
      const refreshed = await this.refreshAccessToken();
      if (refreshed) {
        headers["Authorization"] = `Bearer ${this.accessToken}`;
        const retryResponse = await fetch(`${API_BASE}${path}`, {
          ...options,
          headers,
        });
        if (!retryResponse.ok) {
          throw new ApiError(retryResponse.status, await retryResponse.text());
        }
        return retryResponse.json();
      }
      this.clearTokens();
      if (typeof window !== "undefined") {
        window.location.href = "/auth";
      }
    }

    if (!response.ok) {
      const errorBody = await response.text();
      throw new ApiError(response.status, errorBody);
    }

    if (response.status === 204) return {} as T;
    return response.json();
  }

  private async refreshAccessToken(): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE}/api/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: this.refreshToken }),
      });
      if (!response.ok) return false;
      const data = await response.json();
      this.setTokens(data.access_token, data.refresh_token);
      return true;
    } catch {
      return false;
    }
  }

  // Auth
  async register(email: string, password: string, fullName?: string) {
    return this.request<{ access_token: string; refresh_token: string }>(
      "/api/auth/register",
      {
        method: "POST",
        body: JSON.stringify({ email, password, full_name: fullName }),
      }
    );
  }

  async login(email: string, password: string) {
    return this.request<{ access_token: string; refresh_token: string }>(
      "/api/auth/login",
      {
        method: "POST",
        body: JSON.stringify({ email, password }),
      }
    );
  }

  // Profile
  async getProfile() {
    return this.request<any>("/api/profile/me");
  }

  async getFinancialProfile() {
    return this.request<any>("/api/profile/financial");
  }

  async createFinancialProfile(data: any) {
    return this.request<any>("/api/profile/financial", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async updateFinancialProfile(data: any) {
    return this.request<any>("/api/profile/financial", {
      method: "PUT",
      body: JSON.stringify(data),
    });
  }

  // Financial Data CRUD
  async getDebts() { return this.request<any[]>("/api/debts"); }
  async createDebt(data: any) {
    return this.request<any>("/api/debts", { method: "POST", body: JSON.stringify(data) });
  }
  async deleteDebt(id: number) {
    return this.request<void>(`/api/debts/${id}`, { method: "DELETE" });
  }

  async getExpenses() { return this.request<any[]>("/api/expenses"); }
  async createExpense(data: any) {
    return this.request<any>("/api/expenses", { method: "POST", body: JSON.stringify(data) });
  }
  async deleteExpense(id: number) {
    return this.request<void>(`/api/expenses/${id}`, { method: "DELETE" });
  }

  async getIncomeSources() { return this.request<any[]>("/api/income"); }
  async createIncomeSource(data: any) {
    return this.request<any>("/api/income", { method: "POST", body: JSON.stringify(data) });
  }
  async deleteIncomeSource(id: number) {
    return this.request<void>(`/api/income/${id}`, { method: "DELETE" });
  }

  async getInvestments() { return this.request<any[]>("/api/investments"); }
  async createInvestment(data: any) {
    return this.request<any>("/api/investments", { method: "POST", body: JSON.stringify(data) });
  }
  async deleteInvestment(id: number) {
    return this.request<void>(`/api/investments/${id}`, { method: "DELETE" });
  }

  // Analysis
  async getModules() { return this.request<any[]>("/api/modules/"); }

  async runAnalysis(moduleType: string, additionalContext?: string) {
    return this.request<any>(`/api/modules/${moduleType}/analyze`, {
      method: "POST",
      body: JSON.stringify({ module_type: moduleType, additional_context: additionalContext }),
    });
  }

  async getModuleResults(moduleType: string) {
    return this.request<any>(`/api/modules/${moduleType}/results`);
  }

  async getModuleHistory(moduleType: string) {
    return this.request<any[]>(`/api/modules/${moduleType}/history`);
  }

  // Dashboard
  async getDashboard() { return this.request<any>("/api/dashboard"); }
  async getAnalysisHistory(moduleType?: string) {
    const params = moduleType ? `?module_type=${moduleType}` : "";
    return this.request<any[]>(`/api/history${params}`);
  }

  // Subscriptions
  async createCheckoutSession(priceId: string) {
    return this.request<{ checkout_url: string }>(`/api/subscriptions/create-checkout?price_id=${priceId}`, {
      method: "POST",
    });
  }

  async getSubscriptionStatus() {
    return this.request<any>("/api/subscriptions/status");
  }

  async cancelSubscription() {
    return this.request<any>("/api/subscriptions/cancel", { method: "POST" });
  }

  // Export
  getExportUrl(moduleType: string, format: "csv" | "json") {
    return `${API_BASE}/api/export/${moduleType}/${format}`;
  }
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export const api = new ApiClient();
