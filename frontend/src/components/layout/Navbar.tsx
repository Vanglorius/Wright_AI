"use client";

import Link from "next/link";
import { useAuthStore } from "@/lib/store";

export function Navbar() {
  const { user, isAuthenticated, logout } = useAuthStore();

  return (
    <nav className="border-b border-gray-200 bg-white">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          <div className="flex items-center gap-8">
            <Link href="/dashboard" className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600">
                <span className="text-sm font-bold text-white">FC</span>
              </div>
              <span className="text-lg font-bold text-gray-900">
                AI Finance Coach
              </span>
            </Link>

            {isAuthenticated && (
              <div className="hidden md:flex items-center gap-6">
                <Link
                  href="/dashboard"
                  className="text-sm font-medium text-gray-600 hover:text-gray-900"
                >
                  Dashboard
                </Link>
                <Link
                  href="/modules"
                  className="text-sm font-medium text-gray-600 hover:text-gray-900"
                >
                  Modules
                </Link>
                <Link
                  href="/profile"
                  className="text-sm font-medium text-gray-600 hover:text-gray-900"
                >
                  Financial Profile
                </Link>
              </div>
            )}
          </div>

          <div className="flex items-center gap-4">
            {isAuthenticated ? (
              <>
                <span className="text-sm text-gray-500">
                  {user?.email}
                </span>
                <span className="inline-flex items-center rounded-full bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700 ring-1 ring-inset ring-brand-600/20">
                  {user?.subscription_tier?.toUpperCase()}
                </span>
                <button
                  onClick={logout}
                  className="text-sm font-medium text-gray-600 hover:text-gray-900"
                >
                  Sign Out
                </button>
              </>
            ) : (
              <Link href="/auth" className="btn-primary">
                Get Started
              </Link>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
