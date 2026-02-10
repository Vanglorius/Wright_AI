"use client";

import { useEffect, useState, useCallback } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  getCurrentUser,
  createAnalysisJob,
  listJobs,
  getAnalysisJob,
} from "@/lib/api";

const MODULE_NAMES: Record<number, string> = {
  0: "Content Performance DNA",
  1: "Revenue Intelligence",
  2: "Sponsorship Rate Optimizer",
  3: "Growth Trajectory Projection",
};

type User = {
  id: string;
  email: string;
  name: string | null;
  youtube_channel_id: string | null;
  youtube_channel_title: string | null;
  subscription_tier: string;
  youtube_connected: boolean;
};

type Job = {
  id: string;
  status: string;
  current_module: number;
  error_message?: string | null;
  created_at: string;
  completed_at?: string | null;
};

export default function Dashboard() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [runningJob, setRunningJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  // Handle token from OAuth callback
  useEffect(() => {
    const token = searchParams.get("token");
    if (token) {
      localStorage.setItem("cp_token", token);
      // Clean URL
      window.history.replaceState({}, "", "/dashboard");
    }
  }, [searchParams]);

  // Load user and jobs
  useEffect(() => {
    async function load() {
      try {
        const u = await getCurrentUser();
        setUser(u);
        const j = await listJobs();
        setJobs(j);
        // Check for any running job
        const active = j.find(
          (job) => job.status === "pending" || job.status === "running"
        );
        if (active) setRunningJob(active);
      } catch {
        // Not authenticated — redirect to login
        router.push("/");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [router]);

  // Poll running job status
  useEffect(() => {
    if (!runningJob) return;
    const interval = setInterval(async () => {
      try {
        const updated = await getAnalysisJob(runningJob.id);
        setRunningJob(updated);
        if (updated.status === "complete" || updated.status === "failed") {
          setRunningJob(null);
          setAnalyzing(false);
          // Refresh jobs list
          const j = await listJobs();
          setJobs(j);
        }
      } catch {
        // Ignore polling errors
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [runningJob]);

  const startAnalysis = useCallback(async () => {
    setAnalyzing(true);
    try {
      const job = await createAnalysisJob();
      setRunningJob(job);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to start analysis";
      alert(msg);
      setAnalyzing(false);
    }
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse text-brand-600 text-lg">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <nav className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
        <div className="text-xl font-bold text-brand-700">CreatorPulse</div>
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-600">{user?.email}</span>
          <span className="text-xs px-2 py-1 bg-brand-50 text-brand-700 rounded-full font-medium uppercase">
            {user?.subscription_tier}
          </span>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {/* Channel Card */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">
                {user?.youtube_channel_title || "Your Channel"}
              </h2>
              {user?.youtube_channel_id && (
                <p className="text-sm text-gray-500 mt-1">
                  Channel ID: {user.youtube_channel_id}
                </p>
              )}
            </div>
            <button
              onClick={startAnalysis}
              disabled={analyzing || !!runningJob}
              className="gradient-brand text-white px-6 py-3 rounded-xl font-semibold hover:opacity-90 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {analyzing || runningJob ? "Analysis Running..." : "Run New Analysis"}
            </button>
          </div>
        </div>

        {/* Running Analysis Progress */}
        {runningJob && (
          <div className="bg-brand-50 border border-brand-200 rounded-xl p-6 mb-8">
            <h3 className="text-lg font-semibold text-brand-800 mb-4">
              Analysis in Progress
            </h3>
            <div className="space-y-3">
              {Object.entries(MODULE_NAMES).map(([idx, name]) => {
                const moduleIdx = parseInt(idx);
                const current = runningJob.current_module;
                let status: "done" | "running" | "pending" = "pending";
                if (moduleIdx < current) status = "done";
                else if (moduleIdx === current) status = "running";

                return (
                  <div key={idx} className="flex items-center gap-3">
                    <div
                      className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                        status === "done"
                          ? "bg-pulse-green text-white"
                          : status === "running"
                          ? "bg-brand-500 text-white animate-pulse"
                          : "bg-gray-200 text-gray-500"
                      }`}
                    >
                      {status === "done" ? "✓" : moduleIdx + 1}
                    </div>
                    <span
                      className={`text-sm ${
                        status === "running"
                          ? "text-brand-700 font-semibold"
                          : status === "done"
                          ? "text-gray-500"
                          : "text-gray-400"
                      }`}
                    >
                      {name}
                      {status === "running" && " — analyzing..."}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Past Analyses */}
        <h3 className="text-xl font-bold text-gray-900 mb-4">Your Analyses</h3>
        {jobs.length === 0 ? (
          <div className="bg-white rounded-xl border border-gray-100 p-12 text-center">
            <p className="text-gray-500 text-lg mb-4">No analyses yet.</p>
            <p className="text-gray-400">
              Click &quot;Run New Analysis&quot; to get your first CreatorPulse report.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {jobs.map((job) => (
              <div
                key={job.id}
                className="bg-white rounded-xl border border-gray-100 p-4 flex items-center justify-between hover:shadow-sm transition cursor-pointer"
                onClick={() => {
                  if (job.status === "complete") {
                    router.push(`/report/${job.id}`);
                  }
                }}
              >
                <div>
                  <span className="text-sm font-medium text-gray-900">
                    Analysis Report
                  </span>
                  <span className="text-xs text-gray-500 ml-3">
                    {new Date(job.created_at).toLocaleDateString()}
                  </span>
                </div>
                <span
                  className={`text-xs font-semibold px-3 py-1 rounded-full ${
                    job.status === "complete"
                      ? "bg-green-50 text-pulse-green"
                      : job.status === "failed"
                      ? "bg-red-50 text-pulse-red"
                      : "bg-yellow-50 text-pulse-yellow"
                  }`}
                >
                  {job.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
