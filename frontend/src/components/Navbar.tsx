'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { getMe, logout } from '@/lib/api';
import { Sparkles, Menu, X } from 'lucide-react';

export default function Navbar() {
  const [user, setUser] = useState<any>(null);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    getMe()
      .then(setUser)
      .catch(() => setUser(null));
  }, []);

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link href="/" className="flex items-center gap-2">
              <Sparkles className="h-7 w-7 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">
                Hire<span className="text-primary-600">Genie</span>
              </span>
            </Link>
            {user && (
              <div className="hidden sm:flex ml-10 gap-6">
                <Link
                  href="/dashboard"
                  className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
                >
                  Dashboard
                </Link>
                <Link
                  href="/new-analysis"
                  className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
                >
                  New Analysis
                </Link>
              </div>
            )}
          </div>
          <div className="flex items-center gap-4">
            {user ? (
              <>
                <span className="hidden sm:block text-sm text-gray-500">
                  {user.email}
                </span>
                <span className="hidden sm:block text-xs bg-primary-100 text-primary-700 px-2 py-1 rounded-full font-medium uppercase">
                  {user.subscription_tier}
                </span>
                <button onClick={logout} className="btn-secondary text-sm">
                  Logout
                </button>
              </>
            ) : (
              <div className="flex gap-2">
                <Link href="/login" className="btn-secondary text-sm">
                  Login
                </Link>
                <Link href="/register" className="btn-primary text-sm">
                  Sign Up
                </Link>
              </div>
            )}
            <button
              className="sm:hidden"
              onClick={() => setMenuOpen(!menuOpen)}
            >
              {menuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>
      {menuOpen && user && (
        <div className="sm:hidden border-t border-gray-200 py-2 px-4 space-y-2">
          <Link href="/dashboard" className="block py-2 text-gray-700" onClick={() => setMenuOpen(false)}>
            Dashboard
          </Link>
          <Link href="/new-analysis" className="block py-2 text-gray-700" onClick={() => setMenuOpen(false)}>
            New Analysis
          </Link>
        </div>
      )}
    </nav>
  );
}
