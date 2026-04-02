import {
  createContext,
  startTransition,
  useContext,
  useEffect,
  useState,
  type PropsWithChildren,
} from "react";

import { apiFetch } from "../../api/client";
import type { LoginResponse, SessionUser } from "../../api/types";
import { clearToken, getToken, setToken } from "../../lib/storage";

type AuthContextValue = {
  user: SessionUser | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  refreshSession: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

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
    <AuthContext.Provider value={{ user, isLoading, login, logout, refreshSession }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth debe usarse dentro de AuthProvider");
  }
  return context;
}
