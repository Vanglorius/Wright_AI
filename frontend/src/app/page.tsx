'use client';

import Link from 'next/link';
import Navbar from '@/components/Navbar';
import {
  Sparkles,
  FileSearch,
  Target,
  Building2,
  MessageSquare,
  FileText,
  DollarSign,
  Route,
  ArrowRight,
  Zap,
  Clock,
  Shield,
} from 'lucide-react';

const modules = [
  {
    icon: <FileSearch className="h-6 w-6" />,
    title: 'Resume-Job Fit Analyzer',
    desc: 'Deep-match your resume against the job posting with a detailed fit score and gap analysis.',
  },
  {
    icon: <Target className="h-6 w-6" />,
    title: 'ATS Optimization Engine',
    desc: 'Get an ATS-optimized resume version with keyword integration and impact-driven rewrites.',
  },
  {
    icon: <Building2 className="h-6 w-6" />,
    title: 'Company Intelligence Brief',
    desc: 'Research the hiring company — culture, news, competitors, and insider talking points.',
  },
  {
    icon: <MessageSquare className="h-6 w-6" />,
    title: 'Interview Preparation Suite',
    desc: '30+ tailored questions with STAR-framework answers using your actual experience.',
  },
  {
    icon: <FileText className="h-6 w-6" />,
    title: 'Cover Letter Generator',
    desc: 'Two tone-calibrated cover letter versions that connect your strengths to company needs.',
  },
  {
    icon: <DollarSign className="h-6 w-6" />,
    title: 'Salary Negotiation Playbook',
    desc: 'Market salary range, negotiation scripts, and total compensation analysis.',
  },
  {
    icon: <Route className="h-6 w-6" />,
    title: 'Application Strategy Report',
    desc: 'Priority score, networking plan, follow-up timeline, and elevator pitch.',
  },
];

const stats = [
  { icon: <Zap className="h-5 w-5" />, label: '7 AI Modules', desc: 'Complete intelligence' },
  { icon: <Clock className="h-5 w-5" />, label: '< 3 Minutes', desc: 'Full analysis' },
  { icon: <Shield className="h-5 w-5" />, label: 'Context-Aware', desc: 'Cross-module intelligence' },
];

export default function HomePage() {
  return (
    <div className="min-h-screen">
      <Navbar />

      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-br from-primary-600 via-primary-700 to-primary-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
          <div className="max-w-3xl">
            <div className="flex items-center gap-2 mb-4">
              <Sparkles className="h-6 w-6 text-primary-200" />
              <span className="text-primary-200 font-medium text-sm uppercase tracking-wider">
                AI-Powered Job Application Intelligence
              </span>
            </div>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold leading-tight">
              One Upload.
              <br />
              <span className="text-primary-200">Complete Application Intelligence.</span>
            </h1>
            <p className="mt-6 text-lg text-primary-100 max-w-2xl">
              Upload your resume and paste a job posting. HireGenie runs 7 AI analysis
              modules in sequence — each building on the last — to produce a complete
              application intelligence package in minutes.
            </p>
            <div className="mt-8 flex flex-col sm:flex-row gap-4">
              <Link href="/new-analysis" className="btn-primary bg-white text-primary-700 hover:bg-primary-50 text-center text-lg px-8 py-3">
                Start Free Analysis
                <ArrowRight className="inline ml-2 h-5 w-5" />
              </Link>
              <Link href="/register" className="btn-secondary border-primary-300 text-primary-100 hover:bg-primary-800 text-center text-lg px-8 py-3">
                Create Account
              </Link>
            </div>
          </div>
        </div>
        <div className="absolute top-0 right-0 w-1/2 h-full bg-gradient-to-l from-primary-900/20 to-transparent" />
      </section>

      {/* Stats */}
      <section className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {stats.map((stat) => (
              <div key={stat.label} className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 rounded-lg text-primary-600">{stat.icon}</div>
                <div>
                  <p className="font-semibold text-gray-900">{stat.label}</p>
                  <p className="text-sm text-gray-500">{stat.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Modules */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900">
            7 AI Modules, One Unified Pipeline
          </h2>
          <p className="mt-3 text-gray-600 max-w-2xl mx-auto">
            Each module feeds its insights forward. Your interview prep knows your resume
            gaps. Your cover letter reflects the company intel. Everything is connected.
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {modules.map((mod, idx) => (
            <div key={mod.title} className="card group hover:shadow-md transition-shadow">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-primary-50 rounded-lg text-primary-600 group-hover:bg-primary-100 transition-colors">
                  {mod.icon}
                </div>
                <span className="text-xs font-semibold text-gray-400 uppercase">
                  Module {idx + 1}
                </span>
              </div>
              <h3 className="font-semibold text-gray-900">{mod.title}</h3>
              <p className="mt-1.5 text-sm text-gray-500">{mod.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="bg-primary-600 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
          <h2 className="text-3xl font-bold">
            Stop stitching together 7 separate AI prompts.
          </h2>
          <p className="mt-4 text-primary-100 max-w-2xl mx-auto">
            2 free analyses per month. No credit card required.
          </p>
          <Link
            href="/new-analysis"
            className="mt-8 inline-block btn-primary bg-white text-primary-700 hover:bg-primary-50 text-lg px-8 py-3"
          >
            Try HireGenie Free
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-primary-400" />
              <span className="font-bold text-white">HireGenie</span>
            </div>
            <p className="text-sm">&copy; 2026 Vanglorius Digital Ventures LLC</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
