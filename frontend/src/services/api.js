// ============================================================
// frontend/src/services/api.js — Axios HTTP Client
// ============================================================
// This file creates a single Axios instance used by the whole app.
// All API calls go through this instance so:
//   - The base URL is configured in one place
//   - JWT tokens are attached automatically
//   - Errors are handled consistently
//
// Base URL logic:
//   - In development:  Vite proxies /api/* → http://localhost:8000/*
//                      (see vite.config.js proxy setting)
//   - In production:   Set VITE_API_URL in your .env file
// ============================================================

import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "/api",
  headers: {
    "Content-Type": "application/json",
  },
});

// ----------------------------------------------------------
// Request interceptor — attach JWT to every outgoing request
// ----------------------------------------------------------
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token && config.headers) {
    // The backend's get_current_user() dependency looks for this header
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ----------------------------------------------------------
// Response interceptor — handle errors globally
// ----------------------------------------------------------
api.interceptors.response.use(
  // Success: pass the response through unchanged
  (response) => response,

  // Error: inspect the status code and handle accordingly
  (error) => {
    const status = error.response?.status;

    // FIX: Auto-logout on 401 Unauthorized
    // Without this, an expired token leaves the user stuck on the
    // dashboard seeing "Unable to load data" instead of /login.
    // We check that we're NOT already on /login to avoid redirect loops.
    if (status === 401 && !window.location.pathname.includes("/login")) {
      localStorage.removeItem("token");
      window.location.href = "/login";
      // Return a rejected promise so the calling code doesn't need to
      // handle this case — navigation has already happened.
      return Promise.reject(error);
    }

    // For all other errors: log them and pass them to the caller
    console.error(
      "API error:",
      error.config?.method?.toUpperCase(),
      error.config?.url,
      "→",
      status,
      error.response?.data?.detail ?? error.message
    );

    return Promise.reject(error);
  }
);

export default api;
