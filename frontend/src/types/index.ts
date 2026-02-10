// ── User & Auth ──
export interface User {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_verified: boolean;
  subscription_tier: "free" | "premium" | "pro" | "advisor";
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// ── Financial Profile ──
export interface FinancialProfile {
  id: number;
  user_id: number;
  monthly_income: number | null;
  monthly_expenses: number | null;
  monthly_expenses_breakdown: Record<string, number> | null;
  total_debt: number | null;
  total_savings: number | null;
  total_investments: number | null;
  age: number | null;
  dependents: number;
  filing_status: string | null;
  state_of_residence: string | null;
  employment_type: string | null;
  target_retirement_age: number | null;
  financial_goals: string[] | null;
  risk_tolerance: string | null;
  created_at: string;
  updated_at: string;
}

// ── Financial Data ──
export interface DebtItem {
  id: number;
  user_id: number;
  label: string;
  debt_type: string;
  balance: number;
  interest_rate: number;
  minimum_payment: number;
  extra_payment: number;
  created_at: string;
}

export interface ExpenseCategory {
  id: number;
  user_id: number;
  category: string;
  monthly_amount: number;
  is_essential: boolean;
  is_subscription: boolean;
  notes: string | null;
  created_at: string;
}

export interface IncomeSource {
  id: number;
  user_id: number;
  source_type: string;
  amount: number;
  frequency: string;
  is_w2: boolean;
  is_1099: boolean;
  employer_match_401k: number | null;
  has_benefits: boolean;
  created_at: string;
}

export interface InvestmentAccount {
  id: number;
  user_id: number;
  account_type: string;
  account_label: string;
  balance: number;
  monthly_contribution: number;
  allocation: Record<string, number> | null;
  created_at: string;
}

// ── Analysis ──
export type ModuleType =
  | "personal_finance_audit"
  | "investment_portfolio"
  | "debt_avalanche"
  | "hidden_money"
  | "tax_strategy"
  | "emergency_fund"
  | "retirement_roadmap";

export interface ModuleInfo {
  id: number;
  module_type: ModuleType;
  name: string;
  description: string;
  is_available: boolean;
  last_analysis: string | null;
}

export interface AnalysisRun {
  id: number;
  user_id: number;
  module_type: string;
  status: "pending" | "processing" | "completed" | "failed";
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
}

export interface AnalysisResult {
  id: number;
  run_id: number;
  module_type: string;
  health_score: number | null;
  result_data: Record<string, any>;
  recommendations: any[] | null;
  summary: string | null;
  confidence: number | null;
  created_at: string;
}

export interface AnalysisFullResponse {
  run: AnalysisRun;
  result: AnalysisResult | null;
}

// ── Dashboard ──
export interface DashboardData {
  overall_health_score: number | null;
  module_scores: Record<string, number | null>;
  recent_analyses: AnalysisRun[];
  top_recommendations: any[];
  financial_snapshot: {
    monthly_income: number | null;
    monthly_expenses: number | null;
    total_debt: number | null;
    total_savings: number | null;
    total_investments: number | null;
    net_worth: number | null;
  };
}

// ── Module Config ──
export const MODULE_CONFIG: Record<
  ModuleType,
  { id: number; name: string; description: string; icon: string; color: string }
> = {
  personal_finance_audit: {
    id: 1,
    name: "Personal Finance Audit",
    description: "Analyze your overall financial health",
    icon: "ClipboardCheck",
    color: "bg-blue-500",
  },
  investment_portfolio: {
    id: 2,
    name: "Investment Portfolio Builder",
    description: "Build a diversified portfolio",
    icon: "TrendingUp",
    color: "bg-green-500",
  },
  debt_avalanche: {
    id: 3,
    name: "Debt Avalanche Optimizer",
    description: "Optimize your debt payoff strategy",
    icon: "Snowflake",
    color: "bg-red-500",
  },
  hidden_money: {
    id: 4,
    name: "Hidden Money Finder",
    description: "Find spending leaks and hidden savings",
    icon: "Search",
    color: "bg-yellow-500",
  },
  tax_strategy: {
    id: 5,
    name: "Tax Strategy Maximizer",
    description: "Find missed deductions and credits",
    icon: "Receipt",
    color: "bg-purple-500",
  },
  emergency_fund: {
    id: 6,
    name: "Emergency Fund Calculator",
    description: "Calculate and plan your safety net",
    icon: "Shield",
    color: "bg-orange-500",
  },
  retirement_roadmap: {
    id: 7,
    name: "Early Retirement Roadmap",
    description: "Project and accelerate your retirement",
    icon: "Sunset",
    color: "bg-indigo-500",
  },
};
