import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

import * as authApi from "../api/auth";
import { getStoredToken, setStoredToken } from "../api/client";

interface AuthContextValue {
  token: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => getStoredToken());

  const login = async (email: string, password: string) => {
    const { access_token } = await authApi.login(email, password);
    setStoredToken(access_token);
    setToken(access_token);
  };

  const signup = async (email: string, password: string) => {
    const { access_token } = await authApi.signup(email, password);
    setStoredToken(access_token);
    setToken(access_token);
  };

  const logout = () => {
    setStoredToken(null);
    setToken(null);
  };

  const value = useMemo<AuthContextValue>(
    () => ({ token, isAuthenticated: token !== null, login, signup, logout }),
    [token],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
