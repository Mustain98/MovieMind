"use client";

import { useEffect, useState } from "react";
import { clearToken, getCurrentUser, getToken, User } from "./api";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);

  async function refresh() {
    try {
      setUser(await getCurrentUser());
    } catch {
      clearToken();
      setUser(null);
    } finally {
      setReady(true);
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  return {
    user,
    ready,
    isSignedIn: Boolean(getToken() && user),
    isAdmin: Boolean(user?.is_superuser),
    refresh,
  };
}
