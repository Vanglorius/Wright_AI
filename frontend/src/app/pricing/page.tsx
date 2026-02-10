"use client";

import { useRouter } from "next/navigation";
import { createCheckout } from "@/lib/api";

const TIERS = [
  {
    name: "Free",
    price: "$0",
    period: "",
    features: ["1 basic analysis/month", "Modules 1 & 7 only", "1 channel"],
    tier: "free",
    highlight: false,
  },
  {
    name: "Creator",
    price: "$9.99",
    period: "/mo",
    features: [
      "4 full analyses/month",
      "All 4 modules",
      "1 channel",
      "Export reports",
    ],
    tier: "creator",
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
    tier: "pro",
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
    tier: "agency",
    highlight: false,
  },
];

export default function PricingPage() {
  const router = useRouter();

  async function handleCheckout(tier: string) {
    if (tier === "free") {
      router.push("/dashboard");
      return;
    }
    try {
      const { checkout_url } = await createCheckout(tier);
      window.location.href = checkout_url;
    } catch {
      alert("Failed to create checkout. Please try again.");
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <nav className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
        <button
          onClick={() => router.push("/dashboard")}
          className="text-brand-600 hover:text-brand-800 font-medium text-sm"
        >
          ← Dashboard
        </button>
        <div className="text-xl font-bold text-brand-700">CreatorPulse</div>
        <div />
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-16">
        <h1 className="text-3xl font-bold text-center text-gray-900 mb-4">
          Choose Your Plan
        </h1>
        <p className="text-center text-gray-600 mb-12 max-w-xl mx-auto">
          All plans include access to the unified AI analysis pipeline.
          Upgrade anytime to unlock more analyses and features.
        </p>

        <div className="grid md:grid-cols-4 gap-6">
          {TIERS.map((tier) => (
            <div
              key={tier.name}
              className={`bg-white rounded-xl p-6 border ${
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
                onClick={() => handleCheckout(tier.tier)}
                className={`w-full py-2 rounded-lg font-semibold transition ${
                  tier.highlight
                    ? "gradient-brand text-white hover:opacity-90"
                    : "bg-gray-100 text-gray-800 hover:bg-gray-200"
                }`}
              >
                {tier.tier === "free" ? "Current Plan" : "Upgrade"}
              </button>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
