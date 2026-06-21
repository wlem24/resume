// ============================================================
// frontend/src/services/auth.js — Authentication Helpers
// ============================================================
// Thin wrappers around api.js for auth-specific calls.
// Token management functions live here so they are in one place.
// ============================================================

import api from "./api";

// ----------------------------------------------------------
// API calls
// ----------------------------------------------------------

/** Send registration data to the backend. Returns the new UserResponse. */
export async function register(data) {
  return api.post("/auth/register", data);
}

/** Send email/password, returns { access_token, token_type }. */
export async function login(credentials) {
  return api.post("/auth/login", credentials);
}

/** Fetch the profile of the currently logged-in user. Protected route. */
export async function getCurrentUser() {
  return api.get("/auth/me");
}

// ----------------------------------------------------------
// Token management
// ----------------------------------------------------------

/** Persist the JWT in localStorage so it survives page refresh. */
export function setToken(token) {
  localStorage.setItem("token", token);
}

/** Read the stored JWT (null if not logged in). */
export function getToken() {
  return localStorage.getItem("token");
}

/**
 * Clear the stored token and redirect to the login page.
 *
 * Using window.location.href (full page reload) instead of React Router's
 * navigate() is intentional here: it clears all React state, which
 * ensures no stale authenticated data lingers in memory after logout.
 */
export function logout() {
  localStorage.removeItem("token");
  window.location.href = "/login";
}
