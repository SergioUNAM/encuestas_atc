import {
  startTransition,
  useEffect,
  useState,
  type PropsWithChildren,
} from "react";

import { apiFetch } from "../../api/client";
import type { LoginResponse, SessionUser } from "../../api/types";
import { clearToken, getToken, setToken } from "../../lib/storage";
import { AuthContext } from "./auth-context-value";

export function AuthProvider({ children }: PropsWithChildren) {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  async function refreshSession() {
    if (!getToken()) {
      setUser(null);
      setIsLoading(false);
      return;
    }

    try {
      const currentUser = await apiFetch<SessionUser>("/auth/me");
      startTransition(() => {
        setUser(currentUser);
        setIsLoading(false);
      });
    } catch {
      clearToken();
      startTransition(() => {
        setUser(null);
        setIsLoading(false);
      });
    }
  }

  async function login(email: string, password: string) {
    const response = await apiFetch<LoginResponse>("/auth/login", {
      method: "POST",
      auth: false,
      body: JSON.stringify({ email, password }),
    });
    setToken(response.access_token);
    await refreshSession();
  }

  function logout() {
    clearToken();
    startTransition(() => {
      setUser(null);
      setIsLoading(false);
    });
  }

  useEffect(() => {
    void refreshSession();
  }, []);

  return (
    <AuthContext.Provider
      value={{ user, isLoading, login, logout, refreshSession }}
    >
      {children}
    </AuthContext.Provider>
  );
}
