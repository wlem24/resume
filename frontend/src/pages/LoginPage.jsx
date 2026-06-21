import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { login } from "../services/auth";
import {
  IconBrain, IconSparkles, IconCheck,
  IconEye, IconEyeOff, IconAlertCircle, IconArrowRight,
} from "../components/ui/Icons";

// ── Features shown on the brand panel ───────────────────
const FEATURES = [
  { label: "AI-powered resume evaluation in seconds" },
  { label: "Match score against any job description" },
  { label: "Skill gap analysis and coaching tips" },
];

export default function LoginPage() {
  const { user, signIn } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail]       = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd]   = useState(false);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState("");

  // Already logged in → go to dashboard
  if (user) return <Navigate to="/dashboard" replace />;

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      // login() → POST /auth/login → { access_token, token_type }
      const res = await login({ email, password });
      // signIn() stores token + fetches /auth/me → updates AuthContext
      await signIn(res.data.access_token);
      navigate("/dashboard");
    } catch (err) {
      setError(err?.response?.data?.detail || "Invalid email or password. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-shell">

      {/* ── Left: Brand panel ─────────────────────── */}
      <div className="auth-brand">
        <div className="auth-brand-logo">
          <div className="auth-brand-logo-icon">
            <IconBrain size={22} />
          </div>
          ResumeAI
        </div>

        <div>
          <h1 className="auth-brand-headline">
            Evaluate resumes<br />with AI precision
          </h1>
          <p className="auth-brand-sub">
            Get instant, structured feedback on any resume — match scores,
            skill gaps, and hiring recommendations powered by GPT-4.
          </p>
          <div className="auth-features">
            {FEATURES.map((f) => (
              <div key={f.label} className="auth-feature-item">
                <div className="auth-feature-icon">
                  <IconCheck size={14} />
                </div>
                {f.label}
              </div>
            ))}
          </div>
        </div>

        <p className="auth-brand-footer">
          © {new Date().getFullYear()} ResumeAI — Built with FastAPI + React
        </p>
      </div>

      {/* ── Right: Login form ─────────────────────── */}
      <div className="auth-form-panel">
        <div style={{ maxWidth: 380, width: "100%" }}>

          {/* Header */}
          <div className="auth-form-header">
            <div className="flex items-center gap-2 mb-4">
              <span className="badge badge-indigo">
                <IconSparkles size={12} />
                AI Powered
              </span>
            </div>
            <h2 className="auth-form-title">Welcome back</h2>
            <p className="auth-form-subtitle">
              Sign in to your account to continue.&nbsp;
              <Link to="/register">Create account</Link>
            </p>
          </div>

          {/* Error alert */}
          {error && (
            <div className="alert alert-error">
              <IconAlertCircle size={16} />
              {error}
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} noValidate>

            <div className="field">
              <label className="field-label" htmlFor="email">Email address</label>
              <input
                id="email"
                type="email"
                className="field-input"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                required
                autoComplete="email"
                autoFocus
              />
            </div>

            <div className="field">
              <label className="field-label" htmlFor="password">Password</label>
              <div className="field-input-wrap">
                <input
                  id="password"
                  type={showPwd ? "text" : "password"}
                  className="field-input field-input-with-btn"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  required
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="field-input-action"
                  onClick={() => setShowPwd((v) => !v)}
                  aria-label={showPwd ? "Hide password" : "Show password"}
                  tabIndex={-1}
                >
                  {showPwd ? <IconEyeOff size={16} /> : <IconEye size={16} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              className="btn btn-primary btn-lg btn-full"
              disabled={loading}
              style={{ marginTop: "var(--s2)" }}
            >
              {loading ? (
                <>
                  <span className="spinner" />
                  Signing in...
                </>
              ) : (
                <>
                  Sign in
                  <IconArrowRight size={16} />
                </>
              )}
            </button>

          </form>

          {/* Footer link */}
          <div className="divider-text" style={{ marginTop: "var(--s6)" }}>or</div>
          <p style={{ textAlign: "center", fontSize: "var(--text-sm)", color: "var(--text-muted)" }}>
            Don&apos;t have an account?{" "}
            <Link to="/register" style={{ color: "var(--primary)", fontWeight: 500 }}>
              Create one free
            </Link>
          </p>

        </div>
      </div>

    </div>
  );
}
