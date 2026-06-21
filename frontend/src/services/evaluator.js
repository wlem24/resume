// ============================================================
// frontend/src/services/evaluator.js — Resume Evaluation API
// ============================================================
// Sends the resume PDF, job description, and optional prompt
// to the backend POST /evaluate/ endpoint.
//
// IMPORTANT: We use FormData (multipart/form-data), NOT JSON.
// File uploads require multipart encoding — JSON cannot carry
// binary file content.
// ============================================================

import api from "./api";

/**
 * Submit a resume for AI evaluation.
 *
 * @param {File}   file            - The PDF resume file object
 * @param {string} jobDescription  - The job description text
 * @param {string} [prompt=""]     - Optional extra instructions for the AI
 * @returns {Promise<AxiosResponse>} Response containing { result: string }
 */
export async function evaluateResume(file, jobDescription, prompt = "") {
  // Build a FormData object — the only way to send a file via HTTP
  const formData = new FormData();
  formData.append("resume", file);                   // key must match FastAPI Form field name
  formData.append("job_description", jobDescription); // required
  formData.append("prompt", prompt);                 // optional

  // Send as multipart/form-data.
  // Axios detects the FormData object and sets the encoding automatically.
  // Do NOT pass a headers override here — it would overwrite the boundary
  // that axios generates, causing the server to reject the upload.
  return api.post("/evaluate/", formData);
}
