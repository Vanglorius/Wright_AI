"use client";

import { getGoogleLoginUrl } from "@/lib/api";

const MODULES = [
  {
    num: 1,
    title: "Content Performance DNA",
    desc: "Identify the hidden patterns that separate your top-performing content from the rest.",
  },
  {
    num: 2,
    title: "Revenue Intelligence",
    desc: "Map your revenue streams and quantify the dollars you're leaving on the table.",
  },
  {
    num: 3,
    title: "Sponsorship Rate Optimizer",
    desc: "Get a data-backed rate card with tiered pricing and brand matching.",
  },
  {
    num: 7,
    title: "Growth Trajectory Projection",
    desc: "See your 3/6/12-month projections with a prioritized action plan.",
  },
];

const TIERS = [
  {
    name: "Free",
    price: "$0",
    period: "",
    features: ["1 basic analysis/month", "Modules 1 & 7 only", "1 channel"],
    cta: "Get Started",
    highlight: false,
  },
  {
    name: "Creator",
    price: "$9.99",
    period: "/mo",
    features: ["4 full analyses/month", "All 4 modules", "1 channel", "Export reports"],
    cta: "Start Free Trial",
    highlight: true,
  },
  {
    name: "Pro",
    price: "$24.99",
    period: "/mo",
    features: [
      "Unlimited analyses",
      "Multi-channel support",
      "Priority processing",
      "PDF exports",
    ],
    cta: "Go Pro",
    highlight: false,
  },
  {
    name: "Agency",
    price: "$79.99",
    period: "/mo",
    features: [
      "Up to 10 channels",
      "White-label reports",
      "Team access",
      "API access",
    ],
    cta: "Contact Sales",
    highlight: false,
  },
];

export default function LandingPage() {
  async function handleLogin() {
    try {
      const { authorization_url } = await getGoogleLoginUrl();
      window.location.href = authorization_url;
    } catch {
      alert("Failed to initiate login. Please try again.");
    }
  }

  return (
    <div className="min-h-screen">
      {/* Hero */}
      <header className="gradient-brand text-white">
        <nav className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <div className="text-2xl font-bold tracking-tight">CreatorPulse</div>
          <button
            onClick={handleLogin}
            className="bg-white text-brand-700 px-5 py-2 rounded-lg font-semibold hover:bg-brand-50 transition"
          >
            Sign In with YouTube
          </button>
        </nav>

        <div className="max-w-4xl mx-auto px-6 py-24 text-center">
          <h1 className="text-5xl md:text-6xl font-extrabold leading-tight mb-6">
            Stop Guessing.
            <br />
            Start Optimizing.
          </h1>
          <p className="text-xl text-brand-100 max-w-2xl mx-auto mb-10">
            CreatorPulse runs a unified AI analysis pipeline on your YouTube data —
            synthesizing content performance, revenue intelligence, sponsorship pricing,
            and growth projections into one actionable report.
          </p>
          <button
            onClick={handleLogin}
            className="bg-white text-brand-700 px-8 py-4 rounded-xl text-lg font-bold hover:bg-brand-50 transition shadow-lg"
          >
            Connect Your YouTube Channel
          </button>
          <p className="mt-4 text-sm text-brand-200">
            Free tier available. No credit card required.
          </p>
        </div>
      </header>

      {/* Problem / Solution */}
      <section className="max-w-5xl mx-auto px-6 py-20">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Replace 7 Separate AI Sessions with One Click
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Creators spend 2-3 hours per month running disconnected prompts across
            separate AI sessions. CreatorPulse connects everything into a single
            intelligence pipeline where each insight builds on the last.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8">
          {MODULES.map((m) => (
            <div
              key={m.num}
              className="bg-white rounded-xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition"
            >
              <div className="flex items-center gap-3 mb-3">
                <span className="w-8 h-8 rounded-full gradient-brand text-white flex items-center justify-center text-sm font-bold">
                  {m.num}
                </span>
                <h3 className="text-lg font-semibold text-gray-900">{m.title}</h3>
              </div>
              <p className="text-gray-600">{m.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing */}
      <section className="bg-white py-20">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Simple, Transparent Pricing
          </h2>
          <div className="grid md:grid-cols-4 gap-6">
            {TIERS.map((tier) => (
              <div
                key={tier.name}
                className={`rounded-xl p-6 border ${
                  tier.highlight
                    ? "border-brand-500 ring-2 ring-brand-200 shadow-lg"
                    : "border-gray-200"
                }`}
              >
                {tier.highlight && (
                  <span className="text-xs font-semibold text-brand-600 uppercase tracking-wide">
                    Most Popular
                  </span>
                )}
                <h3 className="text-xl font-bold mt-2">{tier.name}</h3>
                <div className="mt-2 mb-4">
                  <span className="text-3xl font-extrabold">{tier.price}</span>
                  <span className="text-gray-500">{tier.period}</span>
                </div>
                <ul className="space-y-2 mb-6">
                  {tier.features.map((f) => (
                    <li key={f} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-pulse-green mt-0.5">&#10003;</span>
                      {f}
                    </li>
                  ))}
                </ul>
                <button
                  onClick={handleLogin}
                  className={`w-full py-2 rounded-lg font-semibold transition ${
                    tier.highlight
                      ? "gradient-brand text-white hover:opacity-90"
                      : "bg-gray-100 text-gray-800 hover:bg-gray-200"
                  }`}
                >
                  {tier.cta}
                </button>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="max-w-7xl mx-auto px-6 py-12 text-center text-sm text-gray-500">
        <p>&copy; {new Date().getFullYear()} Vanglorius Digital Ventures LLC. All rights reserved.</p>
      </footer>
    </div>
  );
}
