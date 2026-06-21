import { NavLink } from "react-router-dom";
import { useAuth } from "../../contexts/AuthContext";
import { useTheme } from "../../contexts/ThemeContext";
import {
  IconBrain, IconLayoutDashboard, IconZap,
  IconSun, IconMoon, IconLogOut,
} from "../ui/Icons";

export default function Navbar() {
  const { user, signOut } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const initials = user?.name
    ? user.name.split(" ").map((n) => n[0]).join("").toUpperCase().slice(0, 2)
    : user?.email?.[0]?.toUpperCase() ?? "?";

  return (
    <header className="navbar">
      <div className="navbar-inner">

        {/* ── Brand ─────────────────────────────────── */}
        <NavLink to="/dashboard" className="navbar-brand">
          <div className="navbar-brand-icon">
            <IconBrain size={16} />
          </div>
          ResumeAI
        </NavLink>

        {/* ── Primary nav ───────────────────────────── */}
        <nav className="navbar-nav">
          <NavLink
            to="/dashboard"
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            <IconLayoutDashboard size={16} />
            <span>Dashboard</span>
          </NavLink>

          <NavLink
            to="/evaluate"
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            <IconZap size={16} />
            <span>Evaluate</span>
          </NavLink>
        </nav>

        {/* ── Right side ────────────────────────────── */}
        <div className="navbar-right">

          {/* Theme toggle */}
          <button
            className="icon-btn"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
            title={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
          >
            {theme === "light" ? <IconMoon size={17} /> : <IconSun size={17} />}
          </button>

          {/* User chip */}
          {user && (
            <div className="user-chip">
              <div className="user-avatar">{initials}</div>
              <span>{user.name || user.email}</span>
            </div>
          )}

          {/* Logout */}
          <button className="btn-logout" onClick={signOut} title="Sign out">
            <IconLogOut size={16} />
            <span style={{ display: "none" }}>Sign out</span>
          </button>

        </div>
      </div>
    </header>
  );
}
