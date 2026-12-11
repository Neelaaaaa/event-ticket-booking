import { createContext, useContext, useState } from "react";
import { authApi } from "../api/auth";
import { TOKEN_KEY, decodeToken, isTokenValid } from "../utils/token";

const EMAIL_KEY = "eventhub_email";
const AuthContext = createContext(null);

function loadSavedToken() {
  const token = localStorage.getItem(TOKEN_KEY);
  return isTokenValid(token) ? token : null;
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(loadSavedToken);
  const [email, setEmail] = useState(() => localStorage.getItem(EMAIL_KEY));

  async function login(emailInput, password) {
    const { access_token } = await authApi.login(emailInput, password);
    localStorage.setItem(TOKEN_KEY, access_token);
    localStorage.setItem(EMAIL_KEY, emailInput);
    setToken(access_token);
    setEmail(emailInput);
  }

  async function register(name, emailInput, password) {
    await authApi.register(name, emailInput, password);
    await login(emailInput, password);
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(EMAIL_KEY);
    setToken(null);
    setEmail(null);
  }

  const user = token ? { ...decodeToken(token), email } : null;
  const value = {
    user,
    isLoggedIn: Boolean(user),
    isAdmin: Boolean(user?.isAdmin),
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside <AuthProvider>");
  return context;
}