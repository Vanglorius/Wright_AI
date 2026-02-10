'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import ScoreBadge from '@/components/ScoreBadge';
import { listJobs } from '@/lib/api';
import {
  Plus,
  Clock,
  CheckCircle,
  AlertCircle,
  Loader2,
  Briefcase,
} from 'lucide-react';

const statusConfig: Record<string, { icon: React.ReactNode; color: string; label: string }> = {
  pending: {
    icon: <Clock className="h-4 w-4" />,
    color: 'text-yellow-600 bg-yellow-50',
    label: 'Queued',
  },
  processing: {
    icon: <Loader2 className="h-4 w-4 animate-spin" />,
    color: 'text-blue-600 bg-blue-50',
    label: 'Analyzing',
  },
  completed: {
    icon: <CheckCircle className="h-4 w-4" />,
    color: 'text-green-600 bg-green-50',
    label: 'Complete',
  },
  failed: {
    icon: <AlertCircle className="h-4 w-4" />,
    color: 'text-red-600 bg-red-50',
    label: 'Failed',
  },
};

export default function DashboardPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadJobs();
    const interval = setInterval(loadJobs, 5000); // Poll for updates
    return () => clearInterval(interval);
  }, []);

  async function loadJobs() {
    try {
      const data = await listJobs();
      setJobs(data);
    } catch {
      // If not authenticated, redirect will happen via interceptor
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-10">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <p className="mt-1 text-gray-600">Your application analyses</p>
          </div>
          <Link href="/new-analysis" className="btn-primary flex items-center gap-2">
            <Plus className="h-4 w-4" />
            New Analysis
          </Link>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
          </div>
        ) : jobs.length === 0 ? (
          <div className="card text-center py-16">
            <Briefcase className="h-12 w-12 text-gray-300 mx-auto mb-4" />
            <h2 className="text-xl font-semibold text-gray-700">No analyses yet</h2>
            <p className="mt-2 text-gray-500 max-w-md mx-auto">
              Upload your resume and paste a job posting to generate your first
              application intelligence report.
            </p>
            <Link href="/new-analysis" className="btn-primary inline-flex items-center gap-2 mt-6">
              <Plus className="h-4 w-4" />
              Start Your First Analysis
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {jobs.map((job) => {
              const status = statusConfig[job.status] || statusConfig.pending;
              const fitScore = job.module_results?.fit_analysis?.fit_score?.overall;

              return (
                <Link
                  key={job.id}
                  href={job.status === 'completed' ? `/report/${job.id}` : '#'}
                  className={`card flex items-center justify-between hover:shadow-md transition-shadow ${
                    job.status !== 'completed' ? 'cursor-default' : ''
                  }`}
                >
                  <div className="flex items-center gap-4">
                    <div className={`p-2 rounded-lg ${status.color}`}>
                      {status.icon}
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">
                        {job.job_title || 'Untitled Position'}
                        {job.company_name && (
                          <span className="font-normal text-gray-500">
                            {' '}at {job.company_name}
                          </span>
                        )}
                      </h3>
                      <p className="text-sm text-gray-500">
                        {new Date(job.created_at).toLocaleDateString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric',
                          hour: 'numeric',
                          minute: '2-digit',
                        })}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {job.status === 'processing' && (
                      <span className="text-sm text-blue-600 font-medium">
                        Module {job.current_module}/7 ({Math.round(job.progress_pct)}%)
                      </span>
                    )}
                    {fitScore !== undefined && <ScoreBadge score={fitScore} label="fit" />}
                    <span
                      className={`text-xs font-medium px-2.5 py-1 rounded-full ${status.color}`}
                    >
                      {status.label}
                    </span>
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
