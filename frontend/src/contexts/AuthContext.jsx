import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { getCurrentUser, getToken, setToken, logout as clearAuth } from "../services/auth";

const AuthCtx = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser]       = useState(null);
  const [loading, setLoading] = useState(true);

  // On mount: restore session if a token exists
  useEffect(() => {
    if (!getToken()) { setLoading(false); return; }
    getCurrentUser()
      .then((res) => setUser(res.data))
      .catch(() => { clearAuth(); })   // invalid/expired token → clears + redirects
      .finally(() => setLoading(false));
  }, []);

  // Call after successful login: store token → fetch user profile → update state
  const signIn = useCallback(async (token) => {
    setToken(token);
    const res = await getCurrentUser();
    setUser(res.data);
    return res.data;
  }, []);

  // Clear state and redirect (the underlying logout() does window.location.href)
  const signOut = useCallback(() => {
    setUser(null);
    clearAuth();          // removes token + hard-redirects to /login
  }, []);

  return (
    <AuthCtx.Provider value={{ user, loading, signIn, signOut }}>
      {children}
    </AuthCtx.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthCtx);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
