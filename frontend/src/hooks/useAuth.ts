"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";

export function useAuth(redirectTo = "/auth") {
  const router = useRouter();
  const { user, isAuthenticated, setUser } = useAuthStore();

  useEffect(() => {
    async function checkAuth() {
      if (isAuthenticated) return;

      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("access_token")
          : null;

      if (!token) {
        router.push(redirectTo);
        return;
      }

      try {
        const profile = await api.getProfile();
        setUser(profile);
      } catch {
        router.push(redirectTo);
      }
    }

    checkAuth();
  }, [isAuthenticated, redirectTo, router, setUser]);

  return { user, isAuthenticated };
}
