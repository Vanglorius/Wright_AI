'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import ResumeUploader from '@/components/ResumeUploader';
import { startAnalysis, listResumes } from '@/lib/api';
import { Sparkles, Link as LinkIcon, FileText, ArrowRight } from 'lucide-react';

export default function NewAnalysisPage() {
  const router = useRouter();
  const [resumeId, setResumeId] = useState('');
  const [savedResumes, setSavedResumes] = useState<any[]>([]);
  const [inputMethod, setInputMethod] = useState<'paste' | 'url'>('paste');
  const [jobText, setJobText] = useState('');
  const [jobUrl, setJobUrl] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [fullPipeline, setFullPipeline] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    listResumes()
      .then(setSavedResumes)
      .catch(() => {});
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!resumeId) {
      setError('Please upload or select a resume first.');
      return;
    }
    if (!jobText && !jobUrl) {
      setError('Please provide the job posting text or URL.');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const job = await startAnalysis({
        resumeId,
        jobPostingText: inputMethod === 'paste' ? jobText : undefined,
        jobPostingUrl: inputMethod === 'url' ? jobUrl : undefined,
        companyName: companyName || undefined,
        jobTitle: jobTitle || undefined,
        fullPipeline,
      });
      router.push(`/report/${job.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to start analysis');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-3xl mx-auto px-4 py-10">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">New Analysis</h1>
          <p className="mt-2 text-gray-600">
            Upload your resume and paste a job posting to generate your complete application
            intelligence report.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-8">
          {/* Step 1: Resume */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <span className="bg-primary-600 text-white text-sm w-7 h-7 rounded-full flex items-center justify-center">
                1
              </span>
              Your Resume
            </h2>

            {savedResumes.length > 0 && !resumeId && (
              <div className="mb-4">
                <p className="text-sm text-gray-600 mb-2">Select a saved resume:</p>
                <div className="space-y-2">
                  {savedResumes.map((r) => (
                    <button
                      key={r.id}
                      type="button"
                      onClick={() => setResumeId(r.id)}
                      className="w-full text-left p-3 border border-gray-200 rounded-lg hover:border-primary-400 hover:bg-primary-50 transition-colors flex items-center gap-3"
                    >
                      <FileText className="h-5 w-5 text-gray-400" />
                      <div>
                        <p className="font-medium text-gray-800">{r.name || r.original_filename}</p>
                        <p className="text-xs text-gray-500">
                          Uploaded {new Date(r.created_at).toLocaleDateString()}
                        </p>
                      </div>
                    </button>
                  ))}
                </div>
                <p className="text-sm text-gray-500 mt-3 mb-2">Or upload a new one:</p>
              </div>
            )}

            <ResumeUploader
              onUploaded={(resume) => setResumeId(resume.id)}
            />
          </div>

          {/* Step 2: Job Posting */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <span className="bg-primary-600 text-white text-sm w-7 h-7 rounded-full flex items-center justify-center">
                2
              </span>
              Job Posting
            </h2>

            <div className="flex gap-2 mb-4">
              <button
                type="button"
                onClick={() => setInputMethod('paste')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  inputMethod === 'paste'
                    ? 'bg-primary-100 text-primary-700'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                <FileText className="h-4 w-4" />
                Paste Text
              </button>
              <button
                type="button"
                onClick={() => setInputMethod('url')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  inputMethod === 'url'
                    ? 'bg-primary-100 text-primary-700'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                <LinkIcon className="h-4 w-4" />
                URL
              </button>
            </div>

            {inputMethod === 'paste' ? (
              <textarea
                value={jobText}
                onChange={(e) => setJobText(e.target.value)}
                className="input-field min-h-[200px] resize-y"
                placeholder="Paste the full job description here..."
              />
            ) : (
              <input
                type="url"
                value={jobUrl}
                onChange={(e) => setJobUrl(e.target.value)}
                className="input-field"
                placeholder="https://company.com/jobs/software-engineer"
              />
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Company Name (optional)
                </label>
                <input
                  type="text"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  className="input-field"
                  placeholder="Acme Corp"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Job Title (optional)
                </label>
                <input
                  type="text"
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                  className="input-field"
                  placeholder="Senior Software Engineer"
                />
              </div>
            </div>
          </div>

          {/* Step 3: Pipeline Options */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <span className="bg-primary-600 text-white text-sm w-7 h-7 rounded-full flex items-center justify-center">
                3
              </span>
              Analysis Options
            </h2>

            <div className="space-y-3">
              <label className="flex items-start gap-3 p-3 border border-gray-200 rounded-lg cursor-pointer hover:border-primary-400 transition-colors">
                <input
                  type="radio"
                  checked={fullPipeline}
                  onChange={() => setFullPipeline(true)}
                  className="mt-1"
                />
                <div>
                  <p className="font-medium text-gray-900">Full 7-Module Analysis</p>
                  <p className="text-sm text-gray-500">
                    Fit analysis, ATS optimization, company intel, interview prep, cover
                    letter, salary playbook, and application strategy.
                  </p>
                </div>
              </label>
              <label className="flex items-start gap-3 p-3 border border-gray-200 rounded-lg cursor-pointer hover:border-primary-400 transition-colors">
                <input
                  type="radio"
                  checked={!fullPipeline}
                  onChange={() => setFullPipeline(false)}
                  className="mt-1"
                />
                <div>
                  <p className="font-medium text-gray-900">Quick Analysis (3 Modules)</p>
                  <p className="text-sm text-gray-500">
                    Fit analysis, ATS optimization, and application strategy only. Faster results.
                  </p>
                </div>
              </label>
            </div>
          </div>

          {error && (
            <p className="text-sm text-red-600 bg-red-50 p-4 rounded-lg">{error}</p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full text-lg py-3.5 flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full" />
                Starting Analysis...
              </>
            ) : (
              <>
                <Sparkles className="h-5 w-5" />
                Run Analysis
                <ArrowRight className="h-5 w-5" />
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
