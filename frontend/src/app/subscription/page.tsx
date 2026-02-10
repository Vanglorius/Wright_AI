"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import { Navbar } from "@/components/layout/Navbar";

export default function SubscriptionPage() {
  const router = useRouter();
  const { user, isAuthenticated, setUser } = useAuthStore();
  const [subStatus, setSubStatus] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        if (!isAuthenticated) {
          const token = localStorage.getItem("access_token");
          if (!token) { router.push("/auth"); return; }
          const profile = await api.getProfile();
          setUser(profile);
        }
        const status = await api.getSubscriptionStatus();
        setSubStatus(status);
      } catch {
        router.push("/auth");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleUpgrade(priceId: string) {
    try {
      const { checkout_url } = await api.createCheckoutSession(priceId);
      if (checkout_url) window.location.href = checkout_url;
    } catch {
      alert("Unable to start checkout. Please try again.");
    }
  }

  async function handleCancel() {
    if (!confirm("Are you sure you want to cancel your subscription?")) return;
    try {
      await api.cancelSubscription();
      const status = await api.getSubscriptionStatus();
      setSubStatus(status);
    } catch {
      alert("Unable to cancel. Please try again.");
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Subscription</h1>
        <p className="text-sm text-gray-500 mb-8">Manage your AI Finance Coach subscription</p>

        {/* Current Status */}
        <div className="card mb-8">
          <h2 className="font-semibold text-gray-900 mb-2">Current Plan</h2>
          <div className="flex items-center gap-3">
            <span className="inline-flex items-center rounded-full bg-brand-50 px-3 py-1 text-sm font-semibold text-brand-700 ring-1 ring-inset ring-brand-600/20">
              {subStatus?.tier?.toUpperCase() || "FREE"}
            </span>
            <span className="text-sm text-gray-500">
              Status: {subStatus?.status || "Active"}
            </span>
          </div>
          {subStatus?.current_period_end && (
            <p className="mt-2 text-sm text-gray-500">
              Current period ends: {new Date(subStatus.current_period_end).toLocaleDateString()}
            </p>
          )}
          {subStatus?.tier !== "free" && subStatus?.status === "active" && (
            <button onClick={handleCancel} className="btn-secondary mt-4 text-red-600">
              Cancel Subscription
            </button>
          )}
        </div>

        {/* Plans */}
        {subStatus?.tier === "free" && (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="card ring-2 ring-brand-600">
              <h3 className="text-lg font-semibold">Premium</h3>
              <p className="text-3xl font-bold mt-2">$9.99<span className="text-sm text-gray-500 font-normal">/mo</span></p>
              <ul className="mt-4 space-y-2 text-sm text-gray-600">
                <li>All 7 modules unlimited</li>
                <li>Historical tracking & trends</li>
                <li>PDF & CSV exports</li>
                <li>Cross-module insights</li>
              </ul>
              <button onClick={() => handleUpgrade("premium_monthly")} className="btn-primary w-full mt-6">
                Upgrade to Premium
              </button>
            </div>

            <div className="card">
              <h3 className="text-lg font-semibold">Pro</h3>
              <p className="text-3xl font-bold mt-2">$19.99<span className="text-sm text-gray-500 font-normal">/mo</span></p>
              <ul className="mt-4 space-y-2 text-sm text-gray-600">
                <li>Everything in Premium</li>
                <li>Scenario modeling</li>
                <li>Tax deadline calendar</li>
                <li>Priority AI processing</li>
              </ul>
              <button onClick={() => handleUpgrade("pro_monthly")} className="btn-secondary w-full mt-6">
                Upgrade to Pro
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
