'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import ModuleCard from '@/components/ModuleCard';
import ScoreBadge from '@/components/ScoreBadge';
import { getJobStatus, getReport } from '@/lib/api';
import {
  FileSearch,
  Target,
  Building2,
  MessageSquare,
  FileText,
  DollarSign,
  Route,
  Loader2,
  ArrowLeft,
  Copy,
  Check,
} from 'lucide-react';

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.id as string;

  const [report, setReport] = useState<any>(null);
  const [status, setStatus] = useState('pending');
  const [progress, setProgress] = useState(0);
  const [currentModule, setCurrentModule] = useState(0);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState('');

  useEffect(() => {
    if (!jobId) return;

    async function poll() {
      try {
        const job = await getJobStatus(jobId);
        setStatus(job.status);
        setProgress(job.progress_pct);
        setCurrentModule(job.current_module);

        if (job.status === 'completed') {
          const fullReport = await getReport(jobId);
          setReport(fullReport);
        } else if (job.status === 'failed') {
          setError(job.error_message || 'Analysis failed');
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load report');
      }
    }

    poll();
    const interval = setInterval(() => {
      if (status !== 'completed' && status !== 'failed') {
        poll();
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [jobId, status]);

  function copyToClipboard(text: string, label: string) {
    navigator.clipboard.writeText(text);
    setCopied(label);
    setTimeout(() => setCopied(''), 2000);
  }

  function CopyButton({ text, label }: { text: string; label: string }) {
    return (
      <button
        onClick={() => copyToClipboard(text, label)}
        className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1"
      >
        {copied === label ? (
          <><Check className="h-3.5 w-3.5" /> Copied</>
        ) : (
          <><Copy className="h-3.5 w-3.5" /> Copy</>
        )}
      </button>
    );
  }

  const moduleNames = [
    'Fit Analysis',
    'ATS Optimization',
    'Company Intelligence',
    'Interview Preparation',
    'Cover Letter',
    'Salary Negotiation',
    'Application Strategy',
  ];

  // Loading / processing view
  if (status !== 'completed' && !error) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto px-4 py-20 text-center">
          <Loader2 className="h-12 w-12 animate-spin text-primary-600 mx-auto mb-6" />
          <h1 className="text-2xl font-bold text-gray-900">Analyzing Your Application</h1>
          <p className="mt-2 text-gray-600">
            Running Module {currentModule} of 7:{' '}
            <span className="font-medium">{moduleNames[currentModule - 1] || 'Initializing'}</span>
          </p>

          <div className="mt-8 max-w-md mx-auto">
            <div className="flex justify-between text-sm text-gray-500 mb-2">
              <span>Progress</span>
              <span>{Math.round(progress)}%</span>
            </div>
            <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-primary-600 rounded-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>

          <div className="mt-8 grid grid-cols-7 gap-1 max-w-md mx-auto">
            {moduleNames.map((name, i) => (
              <div
                key={name}
                className={`h-2 rounded-full ${
                  i + 1 < currentModule
                    ? 'bg-green-500'
                    : i + 1 === currentModule
                    ? 'bg-primary-500 animate-pulse'
                    : 'bg-gray-200'
                }`}
                title={name}
              />
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto px-4 py-20 text-center">
          <p className="text-red-600 bg-red-50 p-6 rounded-lg">{error}</p>
          <button onClick={() => router.push('/dashboard')} className="btn-secondary mt-6">
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const r = report?.module_results || {};

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-4xl mx-auto px-4 py-10">
        <button
          onClick={() => router.push('/dashboard')}
          className="flex items-center gap-1 text-gray-500 hover:text-gray-700 mb-6"
        >
          <ArrowLeft className="h-4 w-4" /> Back to Dashboard
        </button>

        {/* Header */}
        <div className="card mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                {report?.job_title || 'Application Report'}
              </h1>
              {report?.company_name && (
                <p className="text-gray-500 mt-1">at {report.company_name}</p>
              )}
            </div>
            {r.fit_analysis?.fit_score?.overall !== undefined && (
              <div className="text-center">
                <ScoreBadge score={r.fit_analysis.fit_score.overall} size="lg" />
                <p className="text-xs text-gray-500 mt-1">Overall Fit</p>
              </div>
            )}
          </div>

          {r.fit_analysis?.fit_score && (
            <div className="grid grid-cols-5 gap-3 mt-6">
              {Object.entries(r.fit_analysis.fit_score)
                .filter(([k]) => k !== 'overall')
                .map(([key, val]) => (
                  <div key={key} className="text-center">
                    <ScoreBadge score={val as number} size="sm" />
                    <p className="text-xs text-gray-500 mt-1 capitalize">
                      {key.replace('_', ' ')}
                    </p>
                  </div>
                ))}
            </div>
          )}
        </div>

        {/* Module Results */}
        <div className="space-y-4">
          {/* Module 1: Fit Analysis */}
          {r.fit_analysis && (
            <ModuleCard
              title="Resume-Job Fit Analysis"
              icon={<FileSearch className="h-5 w-5" />}
              summary={r.fit_analysis.summary || ''}
              score={r.fit_analysis.fit_score?.overall}
              defaultOpen
            >
              <div className="space-y-4">
                {r.fit_analysis.keyword_gaps && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Keyword Gaps</h4>
                    {r.fit_analysis.keyword_gaps.critical?.length > 0 && (
                      <div className="mb-2">
                        <span className="text-xs font-semibold text-red-700 uppercase">Critical</span>
                        <div className="flex flex-wrap gap-1.5 mt-1">
                          {r.fit_analysis.keyword_gaps.critical.map((kw: string) => (
                            <span key={kw} className="px-2 py-0.5 bg-red-50 text-red-700 text-sm rounded">
                              {kw}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                    {r.fit_analysis.keyword_gaps.important?.length > 0 && (
                      <div className="mb-2">
                        <span className="text-xs font-semibold text-yellow-700 uppercase">Important</span>
                        <div className="flex flex-wrap gap-1.5 mt-1">
                          {r.fit_analysis.keyword_gaps.important.map((kw: string) => (
                            <span key={kw} className="px-2 py-0.5 bg-yellow-50 text-yellow-700 text-sm rounded">
                              {kw}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
                {r.fit_analysis.strengths?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Strengths</h4>
                    <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                      {r.fit_analysis.strengths.map((s: string, i: number) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {r.fit_analysis.red_flags?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Red Flags</h4>
                    <ul className="list-disc list-inside text-sm text-red-600 space-y-1">
                      {r.fit_analysis.red_flags.map((f: string, i: number) => (
                        <li key={i}>{f}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 2: ATS Optimization */}
          {r.ats_optimization && (
            <ModuleCard
              title="ATS-Optimized Resume"
              icon={<Target className="h-5 w-5" />}
              summary={r.ats_optimization.summary || ''}
              score={r.ats_optimization.new_ats_score}
            >
              <div className="space-y-4">
                {r.ats_optimization.optimized_resume_text && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-gray-800">Optimized Resume</h4>
                      <CopyButton text={r.ats_optimization.optimized_resume_text} label="resume" />
                    </div>
                    <pre className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 whitespace-pre-wrap max-h-96 overflow-y-auto border">
                      {r.ats_optimization.optimized_resume_text}
                    </pre>
                  </div>
                )}
                {r.ats_optimization.changes_made?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Changes Made</h4>
                    <div className="space-y-2">
                      {r.ats_optimization.changes_made.map((c: any, i: number) => (
                        <div key={i} className="bg-gray-50 p-3 rounded-lg text-sm">
                          <p className="text-red-600 line-through">{c.original}</p>
                          <p className="text-green-700 mt-1">{c.optimized}</p>
                          <p className="text-gray-500 mt-1 text-xs">{c.reason}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 3: Company Intel */}
          {r.company_intel && (
            <ModuleCard
              title="Company Intelligence Brief"
              icon={<Building2 className="h-5 w-5" />}
              summary={r.company_intel.summary || ''}
            >
              <div className="space-y-4 text-sm text-gray-600">
                {r.company_intel.company_overview && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-1">Overview</h4>
                    <p>{r.company_intel.company_overview}</p>
                  </div>
                )}
                {r.company_intel.culture_signals?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-1">Culture Signals</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {r.company_intel.culture_signals.map((s: string, i: number) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {r.company_intel.insider_talking_points?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-1">Insider Talking Points</h4>
                    <ul className="list-decimal list-inside space-y-1">
                      {r.company_intel.insider_talking_points.map((p: string, i: number) => (
                        <li key={i}>{p}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 4: Interview Prep */}
          {r.interview_prep && (
            <ModuleCard
              title="Interview Preparation Suite"
              icon={<MessageSquare className="h-5 w-5" />}
              summary={r.interview_prep.summary || ''}
            >
              <div className="space-y-4">
                {['behavioral', 'technical', 'situational', 'red_flag'].map((cat) => {
                  const questions = r.interview_prep[`${cat}_questions`];
                  if (!questions?.length) return null;
                  return (
                    <div key={cat}>
                      <h4 className="font-medium text-gray-800 mb-2 capitalize">
                        {cat.replace('_', ' ')} Questions ({questions.length})
                      </h4>
                      <div className="space-y-2">
                        {questions.map((q: any, i: number) => (
                          <details key={i} className="bg-gray-50 rounded-lg">
                            <summary className="p-3 cursor-pointer text-sm font-medium text-gray-700 hover:text-gray-900">
                              <span className={`text-xs px-1.5 py-0.5 rounded mr-2 ${
                                q.probability === 'high'
                                  ? 'bg-red-100 text-red-700'
                                  : q.probability === 'medium'
                                  ? 'bg-yellow-100 text-yellow-700'
                                  : 'bg-gray-100 text-gray-600'
                              }`}>
                                {q.probability}
                              </span>
                              {q.question}
                            </summary>
                            <div className="px-3 pb-3 text-sm text-gray-600">
                              <p>{q.suggested_answer}</p>
                              {q.star_framework && (
                                <div className="mt-2 bg-white p-2 rounded text-xs space-y-1">
                                  <p><strong>S:</strong> {q.star_framework.situation}</p>
                                  <p><strong>T:</strong> {q.star_framework.task}</p>
                                  <p><strong>A:</strong> {q.star_framework.action}</p>
                                  <p><strong>R:</strong> {q.star_framework.result}</p>
                                </div>
                              )}
                            </div>
                          </details>
                        ))}
                      </div>
                    </div>
                  );
                })}
                {r.interview_prep.questions_to_ask?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Questions to Ask</h4>
                    <ul className="list-decimal list-inside text-sm text-gray-600 space-y-1">
                      {r.interview_prep.questions_to_ask.map((q: string, i: number) => (
                        <li key={i}>{q}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 5: Cover Letter */}
          {r.cover_letter && (
            <ModuleCard
              title="Cover Letter"
              icon={<FileText className="h-5 w-5" />}
              summary={r.cover_letter.summary || ''}
            >
              <div className="space-y-4">
                {r.cover_letter.formal_version && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-gray-800">Formal Version</h4>
                      <CopyButton text={r.cover_letter.formal_version} label="formal" />
                    </div>
                    <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 whitespace-pre-wrap border">
                      {r.cover_letter.formal_version}
                    </div>
                  </div>
                )}
                {r.cover_letter.conversational_version && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-gray-800">Conversational Version</h4>
                      <CopyButton text={r.cover_letter.conversational_version} label="conversational" />
                    </div>
                    <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 whitespace-pre-wrap border">
                      {r.cover_letter.conversational_version}
                    </div>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 6: Salary Negotiation */}
          {r.salary_negotiation && (
            <ModuleCard
              title="Salary Negotiation Playbook"
              icon={<DollarSign className="h-5 w-5" />}
              summary={r.salary_negotiation.summary || ''}
            >
              <div className="space-y-4 text-sm text-gray-600">
                {r.salary_negotiation.salary_range && (
                  <div className="grid grid-cols-3 gap-4">
                    {['floor', 'midpoint', 'ceiling'].map((level) => (
                      <div key={level} className="text-center bg-gray-50 p-3 rounded-lg">
                        <p className="text-xs text-gray-500 uppercase">{level}</p>
                        <p className="text-lg font-bold text-gray-900">
                          {r.salary_negotiation.salary_range[level]}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
                {r.salary_negotiation.candidate_target && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-1">Your Target</h4>
                    <p>{r.salary_negotiation.candidate_target}</p>
                  </div>
                )}
                {r.salary_negotiation.negotiation_scripts?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Negotiation Scripts</h4>
                    {r.salary_negotiation.negotiation_scripts.map((s: any, i: number) => (
                      <details key={i} className="bg-gray-50 rounded-lg mb-2">
                        <summary className="p-3 cursor-pointer font-medium text-gray-700">
                          {s.scenario}
                        </summary>
                        <div className="px-3 pb-3">
                          <div className="bg-white p-3 rounded border italic">{s.script}</div>
                          {s.psychology && (
                            <p className="mt-2 text-xs text-gray-500">{s.psychology}</p>
                          )}
                        </div>
                      </details>
                    ))}
                  </div>
                )}
              </div>
            </ModuleCard>
          )}

          {/* Module 7: Application Strategy */}
          {r.application_strategy && (
            <ModuleCard
              title="Application Strategy Report"
              icon={<Route className="h-5 w-5" />}
              summary={r.application_strategy.summary || ''}
              score={r.application_strategy.priority_score ? r.application_strategy.priority_score * 10 : undefined}
            >
              <div className="space-y-4 text-sm text-gray-600">
                {r.application_strategy.elevator_pitch && (
                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <h4 className="font-medium text-gray-800">30-Second Elevator Pitch</h4>
                      <CopyButton text={r.application_strategy.elevator_pitch} label="pitch" />
                    </div>
                    <div className="bg-primary-50 p-4 rounded-lg text-primary-800 border border-primary-200 italic">
                      {r.application_strategy.elevator_pitch}
                    </div>
                  </div>
                )}
                {r.application_strategy.submission_checklist?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Submission Checklist</h4>
                    <ul className="space-y-1">
                      {r.application_strategy.submission_checklist.map((item: string, i: number) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-primary-600 mt-0.5">&#9744;</span>
                          {item}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {r.application_strategy.follow_up_timeline?.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-2">Follow-Up Timeline</h4>
                    <div className="space-y-2">
                      {r.application_strategy.follow_up_timeline.map((f: any, i: number) => (
                        <div key={i} className="flex items-start gap-3 bg-gray-50 p-3 rounded-lg">
                          <span className="font-semibold text-primary-600 whitespace-nowrap">
                            {f.day}
                          </span>
                          <div>
                            <p>{f.action}</p>
                            <span className="text-xs text-gray-400">{f.method}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                {r.application_strategy.networking_strategy && (
                  <div>
                    <h4 className="font-medium text-gray-800 mb-1">Networking Strategy</h4>
                    <p>{r.application_strategy.networking_strategy}</p>
                  </div>
                )}
              </div>
            </ModuleCard>
          )}
        </div>
      </div>
    </div>
  );
}
