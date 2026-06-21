import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { register } from "../services/auth";
import {
  IconBrain, IconSparkles, IconCheck,
  IconEye, IconEyeOff, IconAlertCircle, IconArrowRight,
} from "../components/ui/Icons";

const FEATURES = [
  { label: "Unlimited resume evaluations" },
  { label: "AI-generated hiring recommendations" },
  { label: "Save job descriptions for later" },
];

export default function RegisterPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [name, setName]         = useState("");
  const [email, setEmail]       = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd]   = useState(false);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState("");

  if (user) return <Navigate to="/dashboard" replace />;

  async function handleSubmit(e) {
    e.preventDefault();
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      // register() → POST /auth/register → creates the account
      await register({ name, email, password });
      // Redirect to login so the user signs in after registering
      navigate("/login");
    } catch (err) {
      setError(err?.response?.data?.detail || "Registration failed. Please try again.");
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
            Start evaluating<br />smarter today
          </h1>
          <p className="auth-brand-sub">
            Join thousands of recruiters and candidates who use ResumeAI
            to make faster, data-driven hiring decisions.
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

      {/* ── Right: Register form ──────────────────── */}
      <div className="auth-form-panel">
        <div style={{ maxWidth: 380, width: "100%" }}>

          <div className="auth-form-header">
            <div className="flex items-center gap-2 mb-4">
              <span className="badge badge-indigo">
                <IconSparkles size={12} />
                Free to start
              </span>
            </div>
            <h2 className="auth-form-title">Create your account</h2>
            <p className="auth-form-subtitle">
              Already have one?&nbsp;<Link to="/login">Sign in</Link>
            </p>
          </div>

          {error && (
            <div className="alert alert-error">
              <IconAlertCircle size={16} />
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} noValidate>

            <div className="field">
              <label className="field-label" htmlFor="name">Full name</label>
              <input
                id="name"
                type="text"
                className="field-input"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Alice Smith"
                required
                autoComplete="name"
                autoFocus
              />
            </div>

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
              />
            </div>

            <div className="field">
              <label className="field-label" htmlFor="password">
                Password
                <span className="text-xs text-muted" style={{ fontWeight: 400, marginLeft: "var(--s2)" }}>
                  (min. 8 characters)
                </span>
              </label>
              <div className="field-input-wrap">
                <input
                  id="password"
                  type={showPwd ? "text" : "password"}
                  className="field-input field-input-with-btn"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Create a strong password"
                  required
                  minLength={8}
                  autoComplete="new-password"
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
              {/* Password strength hint */}
              {password.length > 0 && (
                <div style={{ display: "flex", gap: "var(--s1)", marginTop: "var(--s2)" }}>
                  {[...Array(4)].map((_, i) => (
                    <div
                      key={i}
                      style={{
                        height: 3,
                        flex: 1,
                        borderRadius: 99,
                        background:
                          password.length > i * 3
                            ? password.length < 8 ? "var(--warning)" : "var(--success)"
                            : "var(--border)",
                        transition: "background .2s",
                      }}
                    />
                  ))}
                </div>
              )}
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
                  Creating account...
                </>
              ) : (
                <>
                  Create account
                  <IconArrowRight size={16} />
                </>
              )}
            </button>

          </form>

          <p style={{
            textAlign: "center",
            fontSize: "var(--text-xs)",
            color: "var(--text-subtle)",
            marginTop: "var(--s5)",
            lineHeight: 1.6,
          }}>
            By creating an account you agree to our Terms of Service and Privacy Policy.
          </p>

        </div>
      </div>

    </div>
  );
}
