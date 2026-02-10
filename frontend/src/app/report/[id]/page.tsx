"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { getAnalysisReport } from "@/lib/api";

type ModuleData = {
  module: string;
  summary: string;
  confidence: number;
  recommendations?: Array<{
    action: string;
    impact: string;
    confidence: number;
    details?: string;
  }>;
  [key: string]: unknown;
};

type ReportData = {
  version: number;
  generated_at: string;
  channel: { id: string; title: string; subscriber_count: number };
  modules: Record<string, ModuleData>;
  executive_summary: string;
};

const MODULE_DISPLAY: Record<string, { title: string; icon: string }> = {
  content_dna: { title: "Content Performance DNA", icon: "🧬" },
  revenue_intel: { title: "Revenue Intelligence", icon: "💰" },
  sponsorship: { title: "Sponsorship Rate Optimizer", icon: "🤝" },
  growth_projection: { title: "Growth Trajectory", icon: "📈" },
};

function ConfidenceBadge({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  const color =
    pct >= 80 ? "text-pulse-green" : pct >= 60 ? "text-pulse-yellow" : "text-pulse-red";
  return (
    <span className={`text-xs font-semibold ${color}`}>{pct}% confidence</span>
  );
}

function RecommendationCard({
  rec,
}: {
  rec: { action: string; impact: string; confidence: number; details?: string };
}) {
  const impactColor =
    rec.impact === "high"
      ? "bg-red-50 text-red-700"
      : rec.impact === "medium"
      ? "bg-yellow-50 text-yellow-700"
      : "bg-green-50 text-green-700";

  return (
    <div className="border border-gray-100 rounded-lg p-4 hover:shadow-sm transition">
      <div className="flex items-start justify-between gap-4">
        <p className="text-sm font-medium text-gray-900">{rec.action}</p>
        <span className={`text-xs px-2 py-0.5 rounded-full font-semibold shrink-0 ${impactColor}`}>
          {rec.impact} impact
        </span>
      </div>
      {rec.details && (
        <p className="text-xs text-gray-500 mt-2">{rec.details}</p>
      )}
    </div>
  );
}

function ModuleSection({ name, data }: { name: string; data: ModuleData }) {
  const [expanded, setExpanded] = useState(true);
  const display = MODULE_DISPLAY[name] || { title: name, icon: "📊" };

  if (data.status === "unavailable") {
    return (
      <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-400">
          {display.icon} {display.title} — Unavailable
        </h3>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition"
      >
        <div className="flex items-center gap-3">
          <span className="text-2xl">{display.icon}</span>
          <h3 className="text-lg font-semibold text-gray-900">{display.title}</h3>
        </div>
        <div className="flex items-center gap-3">
          <ConfidenceBadge value={data.confidence} />
          <span className="text-gray-400">{expanded ? "▲" : "▼"}</span>
        </div>
      </button>

      {expanded && (
        <div className="px-6 pb-6 border-t border-gray-50">
          {/* Summary */}
          <div className="mt-4 p-4 bg-brand-50 rounded-lg">
            <p className="text-sm text-brand-800">{data.summary}</p>
          </div>

          {/* Raw Data Sections */}
          <div className="mt-4 space-y-3">
            {Object.entries(data).map(([key, value]) => {
              if (
                ["module", "summary", "confidence", "recommendations", "status", "error"].includes(key)
              )
                return null;
              return (
                <details key={key} className="group">
                  <summary className="cursor-pointer text-sm font-medium text-gray-700 hover:text-brand-600">
                    {key
                      .replace(/_/g, " ")
                      .replace(/\b\w/g, (c) => c.toUpperCase())}
                  </summary>
                  <pre className="mt-2 p-3 bg-gray-50 rounded-lg text-xs text-gray-600 overflow-x-auto">
                    {JSON.stringify(value, null, 2)}
                  </pre>
                </details>
              );
            })}
          </div>

          {/* Recommendations */}
          {data.recommendations && data.recommendations.length > 0 && (
            <div className="mt-6">
              <h4 className="text-sm font-semibold text-gray-700 mb-3">
                Recommendations
              </h4>
              <div className="space-y-2">
                {data.recommendations.map((rec, i) => (
                  <RecommendationCard key={i} rec={rec} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const [report, setReport] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await getAnalysisReport(params.id as string);
        setReport(data as unknown as ReportData);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load report");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [params.id]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse text-brand-600 text-lg">Loading report...</div>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 text-lg mb-4">{error || "Report not found"}</p>
          <button
            onClick={() => router.push("/dashboard")}
            className="text-brand-600 hover:underline"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <nav className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
        <button
          onClick={() => router.push("/dashboard")}
          className="text-brand-600 hover:text-brand-800 font-medium text-sm"
        >
          ← Back to Dashboard
        </button>
        <div className="text-xl font-bold text-brand-700">CreatorPulse</div>
        <div />
      </nav>

      <main className="max-w-4xl mx-auto px-6 py-8">
        {/* Report Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            {report.channel.title} — Analysis Report
          </h1>
          <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
            <span>
              {report.channel.subscriber_count?.toLocaleString()} subscribers
            </span>
            <span>
              Generated{" "}
              {new Date(report.generated_at).toLocaleDateString("en-US", {
                year: "numeric",
                month: "long",
                day: "numeric",
              })}
            </span>
          </div>
        </div>

        {/* Executive Summary */}
        {report.executive_summary && (
          <div className="bg-brand-600 text-white rounded-xl p-6 mb-8">
            <h2 className="text-lg font-bold mb-2">Executive Summary</h2>
            <p className="text-brand-100 leading-relaxed">
              {report.executive_summary}
            </p>
          </div>
        )}

        {/* Module Sections */}
        <div className="space-y-6">
          {Object.entries(report.modules).map(([name, data]) => (
            <ModuleSection key={name} name={name} data={data as ModuleData} />
          ))}
        </div>
      </main>
    </div>
  );
}
