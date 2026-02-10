"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import { Navbar } from "@/components/layout/Navbar";
import { ScoreGauge } from "@/components/charts/ScoreGauge";
import { formatDate } from "@/lib/utils";
import { MODULE_CONFIG, type ModuleType, type AnalysisFullResponse } from "@/types";

export default function ModulesPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { isAuthenticated, setUser } = useAuthStore();

  const [selectedModule, setSelectedModule] = useState<ModuleType | null>(
    (searchParams.get("selected") as ModuleType) || null
  );
  const [analysisResult, setAnalysisResult] = useState<AnalysisFullResponse | null>(null);
  const [existingResult, setExistingResult] = useState<any>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [additionalContext, setAdditionalContext] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function checkAuth() {
      try {
        if (!isAuthenticated) {
          const token = localStorage.getItem("access_token");
          if (!token) { router.push("/auth"); return; }
          const profile = await api.getProfile();
          setUser(profile);
        }
      } catch {
        router.push("/auth");
        return;
      }
      setLoading(false);
    }
    checkAuth();
  }, []);

  useEffect(() => {
    if (!selectedModule) { setExistingResult(null); return; }
    async function loadExisting() {
      try {
        const result = await api.getModuleResults(selectedModule!);
        setExistingResult(result);
      } catch {
        setExistingResult(null);
      }
    }
    loadExisting();
  }, [selectedModule]);

  async function runAnalysis() {
    if (!selectedModule) return;
    setAnalyzing(true);
    setError("");
    setAnalysisResult(null);

    try {
      const result = await api.runAnalysis(selectedModule, additionalContext || undefined);
      setAnalysisResult(result);
      if (result.result) setExistingResult(result.result);
    } catch (err: any) {
      try {
        const parsed = JSON.parse(err.message);
        setError(parsed.detail || "Analysis failed. Please try again.");
      } catch {
        setError("Analysis failed. Please try again.");
      }
    } finally {
      setAnalyzing(false);
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" />
      </div>
    );
  }

  const activeResult = analysisResult?.result || existingResult;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          Analysis Modules
        </h1>
        <p className="text-sm text-gray-500 mb-8">
          Select a module to run AI-powered financial analysis
        </p>

        {/* Module Grid */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 mb-8">
          {(Object.entries(MODULE_CONFIG) as [ModuleType, typeof MODULE_CONFIG[ModuleType]][]).map(
            ([key, config]) => (
              <button
                key={key}
                onClick={() => { setSelectedModule(key); setAnalysisResult(null); setError(""); }}
                className={`card text-left transition-all hover:shadow-md ${
                  selectedModule === key
                    ? "ring-2 ring-brand-600 shadow-md"
                    : ""
                }`}
              >
                <div className="flex items-start gap-3">
                  <div
                    className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${config.color} text-white font-bold`}
                  >
                    {config.id}
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900 text-sm">
                      {config.name}
                    </h3>
                    <p className="mt-1 text-xs text-gray-500">
                      {config.description}
                    </p>
                  </div>
                </div>
              </button>
            )
          )}
        </div>

        {/* Selected Module Analysis Panel */}
        {selectedModule && (
          <div className="card">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-xl font-bold text-gray-900">
                  {MODULE_CONFIG[selectedModule].name}
                </h2>
                <p className="text-sm text-gray-500">
                  {MODULE_CONFIG[selectedModule].description}
                </p>
              </div>
              {activeResult?.health_score != null && (
                <ScoreGauge score={activeResult.health_score} size="sm" />
              )}
            </div>

            {/* Additional Context */}
            <div className="mb-4">
              <label className="label">Additional Context (optional)</label>
              <textarea
                value={additionalContext}
                onChange={(e) => setAdditionalContext(e.target.value)}
                className="input-field mt-1"
                rows={2}
                placeholder="Any additional details about your financial situation..."
              />
            </div>

            {/* Run Button */}
            <button
              onClick={runAnalysis}
              disabled={analyzing}
              className="btn-primary mb-6"
            >
              {analyzing ? (
                <span className="flex items-center gap-2">
                  <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  Analyzing your finances...
                </span>
              ) : existingResult ? (
                "Re-run Analysis"
              ) : (
                "Run Analysis"
              )}
            </button>

            {error && (
              <div className="rounded-lg bg-red-50 p-4 text-sm text-red-700 mb-6">
                {error}
              </div>
            )}

            {/* Results */}
            {activeResult && (
              <div className="space-y-6">
                {/* Summary */}
                {activeResult.summary && (
                  <div className="rounded-lg bg-blue-50 p-4">
                    <h3 className="font-semibold text-blue-900 mb-1">Summary</h3>
                    <p className="text-sm text-blue-800">{activeResult.summary}</p>
                  </div>
                )}

                {/* Recommendations */}
                {activeResult.recommendations && activeResult.recommendations.length > 0 && (
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-3">
                      Action Plan
                    </h3>
                    <div className="space-y-2">
                      {activeResult.recommendations.map((rec: any, i: number) => (
                        <div
                          key={i}
                          className="flex items-start gap-3 rounded-lg border border-gray-200 p-3"
                        >
                          <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-brand-100 text-xs font-bold text-brand-700">
                            {rec.priority || i + 1}
                          </span>
                          <div className="flex-1">
                            <p className="text-sm font-medium text-gray-900">
                              {rec.action}
                            </p>
                            {(rec.expected_impact || rec.impact) && (
                              <p className="mt-0.5 text-xs text-gray-500">
                                Impact: {rec.expected_impact || rec.impact}
                              </p>
                            )}
                            {rec.timeframe && (
                              <p className="text-xs text-gray-400">
                                Timeframe: {rec.timeframe}
                              </p>
                            )}
                          </div>
                          {rec.difficulty && (
                            <span
                              className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                                rec.difficulty === "easy"
                                  ? "bg-green-50 text-green-700"
                                  : rec.difficulty === "medium"
                                  ? "bg-yellow-50 text-yellow-700"
                                  : "bg-red-50 text-red-700"
                              }`}
                            >
                              {rec.difficulty}
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Detailed Results (collapsible JSON) */}
                {activeResult.result_data && (
                  <details className="group">
                    <summary className="cursor-pointer text-sm font-medium text-gray-600 hover:text-gray-900">
                      View Detailed Analysis Data
                    </summary>
                    <pre className="mt-3 max-h-96 overflow-auto rounded-lg bg-gray-900 p-4 text-xs text-green-400">
                      {JSON.stringify(activeResult.result_data, null, 2)}
                    </pre>
                  </details>
                )}

                {/* Disclaimer */}
                <p className="text-xs text-gray-400 border-t border-gray-200 pt-4">
                  {activeResult.result_data?.disclaimer ||
                    "This analysis is for educational purposes only and does not constitute financial advice."}
                </p>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
