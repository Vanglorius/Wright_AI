import Link from "next/link";

const modules = [
  { name: "Personal Finance Audit", desc: "Complete financial health score (0-100) with prioritized action plan", color: "bg-blue-500" },
  { name: "Investment Portfolio Builder", desc: "Diversified portfolio recommendations based on your risk profile", color: "bg-green-500" },
  { name: "Debt Avalanche Optimizer", desc: "Mathematically optimal debt payoff strategy with interest savings", color: "bg-red-500" },
  { name: "Hidden Money Finder", desc: "Identify spending leaks, unnecessary subscriptions, and overspending", color: "bg-yellow-500" },
  { name: "Tax Strategy Maximizer", desc: "Find missed deductions, credits, and tax-advantaged strategies", color: "bg-purple-500" },
  { name: "Emergency Fund Calculator", desc: "Calculate your ideal safety net and build a plan to reach it", color: "bg-orange-500" },
  { name: "Early Retirement Roadmap", desc: "Project your retirement timeline and find acceleration strategies", color: "bg-indigo-500" },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Hero */}
      <header className="relative overflow-hidden">
        <div className="mx-auto max-w-7xl px-6 py-24 sm:py-32 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <div className="mb-8 flex justify-center">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-brand-600 shadow-lg">
                <span className="text-2xl font-bold text-white">FC</span>
              </div>
            </div>
            <h1 className="text-4xl font-bold tracking-tight text-gray-900 sm:text-6xl">
              AI Finance Coach
            </h1>
            <p className="mt-6 text-lg leading-8 text-gray-600">
              Get the comprehensive financial analysis that typically costs
              $2,000-$5,000 from a human advisor — powered by AI, available
              24/7, and at a fraction of the cost.
            </p>
            <div className="mt-10 flex items-center justify-center gap-x-6">
              <Link href="/auth" className="btn-primary text-base px-6 py-3">
                Start Your Free Analysis
              </Link>
              <Link
                href="#modules"
                className="text-sm font-semibold leading-6 text-gray-900"
              >
                See All 7 Modules <span aria-hidden="true">&rarr;</span>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Stats */}
      <section className="border-y border-gray-200 bg-gray-50 py-16">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
            {[
              { label: "Analysis Modules", value: "7" },
              { label: "Financial Dimensions", value: "7" },
              { label: "Cost vs. Advisor", value: "95% less" },
              { label: "Available", value: "24/7" },
            ].map((stat) => (
              <div key={stat.label} className="text-center">
                <p className="text-3xl font-bold text-brand-600">
                  {stat.value}
                </p>
                <p className="mt-1 text-sm text-gray-600">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Modules */}
      <section id="modules" className="py-24">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-3xl font-bold tracking-tight text-gray-900">
              7-Module Analysis Engine
            </h2>
            <p className="mt-4 text-lg text-gray-600">
              Each module analyzes a different dimension of your financial
              life, delivering interconnected insights no single app can
              provide.
            </p>
          </div>

          <div className="mx-auto mt-16 grid max-w-5xl grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {modules.map((mod, i) => (
              <div
                key={mod.name}
                className="card hover:shadow-md transition-shadow"
              >
                <div className="flex items-start gap-4">
                  <div
                    className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${mod.color} text-white font-bold`}
                  >
                    {i + 1}
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{mod.name}</h3>
                    <p className="mt-1 text-sm text-gray-600">{mod.desc}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="bg-gray-50 py-24">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-3xl font-bold tracking-tight text-gray-900">
              Simple, Transparent Pricing
            </h2>
          </div>

          <div className="mx-auto mt-16 grid max-w-4xl grid-cols-1 gap-8 md:grid-cols-3">
            {/* Free */}
            <div className="card flex flex-col">
              <h3 className="text-lg font-semibold text-gray-900">Free</h3>
              <p className="mt-2 text-3xl font-bold">$0</p>
              <p className="mt-1 text-sm text-gray-500">per month</p>
              <ul className="mt-6 space-y-3 text-sm text-gray-600 flex-1">
                <li>1 module analysis per month</li>
                <li>Basic financial health score</li>
                <li>Limited recommendations</li>
              </ul>
              <Link href="/auth" className="btn-secondary mt-8 w-full">
                Get Started Free
              </Link>
            </div>

            {/* Premium */}
            <div className="card flex flex-col ring-2 ring-brand-600">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">
                  Premium
                </h3>
                <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-700">
                  Popular
                </span>
              </div>
              <p className="mt-2 text-3xl font-bold">$9.99</p>
              <p className="mt-1 text-sm text-gray-500">
                per month ($79.99/year)
              </p>
              <ul className="mt-6 space-y-3 text-sm text-gray-600 flex-1">
                <li>All 7 modules unlimited</li>
                <li>Historical tracking</li>
                <li>Progress monitoring</li>
                <li>PDF exports</li>
                <li>Cross-module insights</li>
              </ul>
              <Link href="/auth" className="btn-primary mt-8 w-full">
                Start Premium
              </Link>
            </div>

            {/* Pro */}
            <div className="card flex flex-col">
              <h3 className="text-lg font-semibold text-gray-900">Pro</h3>
              <p className="mt-2 text-3xl font-bold">$19.99</p>
              <p className="mt-1 text-sm text-gray-500">
                per month ($159.99/year)
              </p>
              <ul className="mt-6 space-y-3 text-sm text-gray-600 flex-1">
                <li>Everything in Premium</li>
                <li>Monthly re-analysis reminders</li>
                <li>Scenario modeling</li>
                <li>Tax deadline calendar</li>
                <li>Priority AI processing</li>
              </ul>
              <Link href="/auth" className="btn-secondary mt-8 w-full">
                Start Pro
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white py-12">
        <div className="mx-auto max-w-7xl px-6 lg:px-8">
          <div className="flex flex-col items-center gap-4 md:flex-row md:justify-between">
            <p className="text-sm text-gray-500">
              &copy; 2026 Vanglorius Digital Ventures LLC. All rights reserved.
            </p>
            <p className="text-xs text-gray-400">
              AI Finance Coach provides educational financial analysis only and
              does not constitute financial advice.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
