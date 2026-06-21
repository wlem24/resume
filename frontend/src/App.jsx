import { BrowserRouter, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./contexts/AuthContext";
import Navbar from "./components/layout/Navbar";
import LoginPage    from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import DashboardPage from "./pages/DashboardPage";
import EvaluatorPage from "./pages/EvaluatorPage";

// Full-page loading screen shown while we verify the stored token
function LoadingScreen() {
  return (
    <div className="loading-screen">
      <div className="spinner spinner-primary" />
    </div>
  );
}

// Redirects to /login if the user is not authenticated.
// Shows LoadingScreen while the auth check is in progress.
function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <LoadingScreen />;
  return user ? children : <Navigate to="/login" replace />;
}

// Navbar should only appear on authenticated pages (not login/register)
function Layout() {
  const { user, loading } = useAuth();
  const location = useLocation();
  const authRoutes = ["/login", "/register"];
  const showNav = user && !loading && !authRoutes.includes(location.pathname);

  return (
    <div className="page-shell">
      {showNav && <Navbar />}
      <Routes>
        <Route path="/" element={<Navigate to={user ? "/dashboard" : "/login"} replace />} />
        <Route path="/login"    element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
        <Route path="/evaluate"  element={<ProtectedRoute><EvaluatorPage /></ProtectedRoute>} />
      </Routes>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Layout />
    </BrowserRouter>
  );
}
