"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import { Navbar } from "@/components/layout/Navbar";
import { ScoreGauge } from "@/components/charts/ScoreGauge";
import { formatCurrency, formatDate, getScoreBgColor, getScoreColor } from "@/lib/utils";
import { MODULE_CONFIG, type DashboardData, type ModuleType } from "@/types";

export default function DashboardPage() {
  const router = useRouter();
  const { user, isAuthenticated, setUser } = useAuthStore();
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        // Check auth
        if (!isAuthenticated) {
          const token = localStorage.getItem("access_token");
          if (!token) {
            router.push("/auth");
            return;
          }
          const profile = await api.getProfile();
          setUser(profile);
        }

        const data = await api.getDashboard();
        setDashboard(data);
      } catch {
        router.push("/auth");
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent mx-auto" />
          <p className="mt-4 text-sm text-gray-500">Loading your financial dashboard...</p>
        </div>
      </div>
    );
  }

  const snap = dashboard?.financial_snapshot;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Financial Dashboard</h1>
            <p className="mt-1 text-sm text-gray-500">
              Your complete financial health at a glance
            </p>
          </div>
          <Link href="/modules" className="btn-primary">
            Run New Analysis
          </Link>
        </div>

        {/* Overall Score + Snapshot */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3 mb-8">
          {/* Health Score */}
          <div className="card flex flex-col items-center justify-center py-8">
            <ScoreGauge
              score={dashboard?.overall_health_score ?? null}
              size="lg"
              label="Overall Financial Health"
            />
            {dashboard?.overall_health_score == null && (
              <p className="mt-4 text-sm text-gray-500 text-center">
                Run your first analysis to see your score
              </p>
            )}
          </div>

          {/* Financial Snapshot */}
          <div className="card lg:col-span-2">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Financial Snapshot
            </h2>
            {snap && Object.keys(snap).length > 0 ? (
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
                <div>
                  <p className="text-sm text-gray-500">Monthly Income</p>
                  <p className="text-xl font-bold text-gray-900">
                    {formatCurrency(snap.monthly_income)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Monthly Expenses</p>
                  <p className="text-xl font-bold text-gray-900">
                    {formatCurrency(snap.monthly_expenses)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Net Worth</p>
                  <p className={`text-xl font-bold ${(snap.net_worth ?? 0) >= 0 ? "text-green-600" : "text-red-600"}`}>
                    {formatCurrency(snap.net_worth)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Total Savings</p>
                  <p className="text-xl font-bold text-gray-900">
                    {formatCurrency(snap.total_savings)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Total Debt</p>
                  <p className="text-xl font-bold text-red-600">
                    {formatCurrency(snap.total_debt)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Investments</p>
                  <p className="text-xl font-bold text-gray-900">
                    {formatCurrency(snap.total_investments)}
                  </p>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <p className="text-sm text-gray-500">
                  Set up your{" "}
                  <Link href="/profile" className="text-brand-600 hover:underline">
                    financial profile
                  </Link>{" "}
                  to see your snapshot.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Module Scores Grid */}
        <div className="mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Module Scores
          </h2>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7">
            {(Object.entries(MODULE_CONFIG) as [ModuleType, typeof MODULE_CONFIG[ModuleType]][]).map(
              ([key, config]) => {
                const score = dashboard?.module_scores?.[key];
                return (
                  <Link
                    key={key}
                    href={`/modules?selected=${key}`}
                    className={`card hover:shadow-md transition-shadow text-center p-4 ${getScoreBgColor(score)}`}
                  >
                    <div className={`mx-auto mb-2 flex h-10 w-10 items-center justify-center rounded-lg ${config.color} text-white font-bold text-sm`}>
                      {config.id}
                    </div>
                    <p className="text-xs font-medium text-gray-700 leading-tight">
                      {config.name}
                    </p>
                    <p className={`mt-2 text-2xl font-bold ${getScoreColor(score)}`}>
                      {score != null ? Math.round(score) : "—"}
                    </p>
                  </Link>
                );
              }
            )}
          </div>
        </div>

        {/* Top Recommendations */}
        {dashboard?.top_recommendations && dashboard.top_recommendations.length > 0 && (
          <div className="card mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Top Recommendations
            </h2>
            <div className="space-y-3">
              {dashboard.top_recommendations.slice(0, 5).map((rec, i) => (
                <div
                  key={i}
                  className="flex items-start gap-3 rounded-lg bg-gray-50 p-4"
                >
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-brand-100 text-xs font-bold text-brand-700">
                    {rec.priority || i + 1}
                  </span>
                  <div>
                    <p className="text-sm font-medium text-gray-900">
                      {rec.action}
                    </p>
                    {rec.expected_impact && (
                      <p className="mt-0.5 text-xs text-gray-500">
                        Impact: {rec.expected_impact}
                      </p>
                    )}
                    {rec.module && (
                      <span className="mt-1 inline-block rounded-full bg-gray-200 px-2 py-0.5 text-xs text-gray-600">
                        {MODULE_CONFIG[rec.module as ModuleType]?.name || rec.module}
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recent Analyses */}
        {dashboard?.recent_analyses && dashboard.recent_analyses.length > 0 && (
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Recent Analyses
            </h2>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="pb-2 text-left font-medium text-gray-500">Module</th>
                    <th className="pb-2 text-left font-medium text-gray-500">Status</th>
                    <th className="pb-2 text-left font-medium text-gray-500">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {dashboard.recent_analyses.map((run) => (
                    <tr key={run.id}>
                      <td className="py-2 font-medium text-gray-900">
                        {MODULE_CONFIG[run.module_type as ModuleType]?.name || run.module_type}
                      </td>
                      <td className="py-2">
                        <span
                          className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                            run.status === "completed"
                              ? "bg-green-50 text-green-700"
                              : run.status === "failed"
                              ? "bg-red-50 text-red-700"
                              : "bg-yellow-50 text-yellow-700"
                          }`}
                        >
                          {run.status}
                        </span>
                      </td>
                      <td className="py-2 text-gray-500">
                        {formatDate(run.created_at)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Disclaimer */}
        <p className="mt-8 text-center text-xs text-gray-400">
          AI Finance Coach provides educational financial analysis only and
          does not constitute financial advice. Consult a qualified financial
          advisor for personalized guidance.
        </p>
      </main>
    </div>
  );
}
