import { useState } from "react";
import { evaluateResume } from "../services/evaluator";
import DropZone from "../components/upload/DropZone";
import {
  IconSparkles, IconAlertCircle, IconRefreshCw, IconZap, IconCheck,
} from "../components/ui/Icons";

const STATUS = { IDLE: "idle", LOADING: "loading", SUCCESS: "success", ERROR: "error" };

// Detect recommendation badge type from result text
function getRecommendationBadge(text) {
  const upper = text.toUpperCase();
  if (upper.includes("HIRE"))  return { label: "HIRE",  cls: "badge-green" };
  if (upper.includes("PASS"))  return { label: "PASS",  cls: "badge-red" };
  if (upper.includes("MAYBE")) return { label: "MAYBE", cls: "badge-amber" };
  return null;
}

// Extract match score from result text (looks for "0–10" or "X/10")
function getMatchScore(text) {
  const m = text.match(/\b([0-9]|10)\s*(?:\/\s*10|out of 10)/i)
            || text.match(/match\s*score[^0-9]*([0-9]|10)/i);
  return m ? parseInt(m[1], 10) : null;
}

export default function EvaluatorPage() {
  const [file, setFile]                     = useState(null);
  const [fileError, setFileError]           = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [prompt, setPrompt]                 = useState("");
  const [status, setStatus]                 = useState(STATUS.IDLE);
  const [result, setResult]                 = useState("");
  const [errorMessage, setErrorMessage]     = useState("");

  function handleFileChange(selectedFile, error) {
    setFile(selectedFile);
    setFileError(error || "");
    if (status === STATUS.SUCCESS || status === STATUS.ERROR) {
      setStatus(STATUS.IDLE);
      setResult("");
      setErrorMessage("");
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();

    if (!file)                    { setErrorMessage("Please upload a PDF resume."); setStatus(STATUS.ERROR); return; }
    if (fileError)                { setErrorMessage(fileError); setStatus(STATUS.ERROR); return; }
    if (!jobDescription.trim())   { setErrorMessage("Please enter the job description."); setStatus(STATUS.ERROR); return; }

    setStatus(STATUS.LOADING);
    setResult("");
    setErrorMessage("");

    try {
      // evaluateResume() → POST /evaluate/ with FormData — API call unchanged
      const res = await evaluateResume(file, jobDescription.trim(), prompt.trim());
      setResult(res.data.result);
      setStatus(STATUS.SUCCESS);
    } catch (err) {
      const detail = err.response?.data?.detail ?? err.message ?? "An unexpected error occurred.";
      setErrorMessage(detail);
      setStatus(STATUS.ERROR);
    }
  }

  function handleReset() {
    setFile(null);
    setFileError("");
    setJobDescription("");
    setPrompt("");
    setStatus(STATUS.IDLE);
    setResult("");
    setErrorMessage("");
  }

  const badge = result ? getRecommendationBadge(result) : null;
  const score = result ? getMatchScore(result) : null;

  return (
    <div className="page-content animate-in">

      {/* ── Header ──────────────────────────────────── */}
      <div className="eval-header">
        <div className="eval-badge">
          <IconSparkles size={12} />
          AI-Powered Evaluation
        </div>
        <h1 className="eval-title">Resume Evaluator</h1>
        <p className="eval-sub">
          Upload a resume and paste a job description. Our AI will score the match,
          identify skill gaps, and give you a hiring recommendation.
        </p>
      </div>

      {/* ── Form card ────────────────────────────────── */}
      <div className="card" style={{ marginBottom: "var(--s6)" }}>
        <form onSubmit={handleSubmit} noValidate>

          {/* Drop zone */}
          <div className="field">
            <label className="field-label">
              Resume PDF
              <span className="field-required"> *</span>
            </label>
            <DropZone file={file} onChange={handleFileChange} />
            {fileError && (
              <p style={{ color: "var(--danger)", fontSize: "var(--text-xs)", marginTop: "var(--s1)" }}>
                {fileError}
              </p>
            )}
          </div>

          <hr className="divider" />

          {/* Job description */}
          <div className="field">
            <label className="field-label" htmlFor="jd">
              Job Description
              <span className="field-required"> *</span>
            </label>
            <textarea
              id="jd"
              className="field-textarea"
              rows={7}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the complete job description here — include required skills, years of experience, responsibilities, and qualifications for the best evaluation accuracy..."
            />
          </div>

          {/* Optional prompt */}
          <div className="field">
            <label className="field-label" htmlFor="prompt">
              Custom Instructions
              <span style={{ color: "var(--text-subtle)", fontWeight: 400, marginLeft: "var(--s2)", fontSize: "var(--text-xs)" }}>
                optional
              </span>
            </label>
            <textarea
              id="prompt"
              className="field-textarea"
              rows={2}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder='e.g. "Focus on Python and cloud skills" or "The candidate has a non-traditional background"'
            />
          </div>

          {/* Error */}
          {status === STATUS.ERROR && (
            <div className="alert alert-error">
              <IconAlertCircle size={16} />
              {errorMessage}
            </div>
          )}

          {/* Submit */}
          <div style={{ display: "flex", gap: "var(--s3)", alignItems: "center" }}>
            <button
              type="submit"
              className="btn btn-primary btn-lg"
              disabled={status === STATUS.LOADING}
            >
              {status === STATUS.LOADING ? (
                <>
                  <span className="spinner" />
                  Evaluating...
                </>
              ) : (
                <>
                  <IconZap size={18} />
                  Evaluate Resume
                </>
              )}
            </button>

            {(file || jobDescription || result) && (
              <button type="button" className="btn btn-ghost btn-sm" onClick={handleReset}>
                <IconRefreshCw size={14} />
                Reset
              </button>
            )}
          </div>

        </form>
      </div>

      {/* ── Loading state ─────────────────────────────── */}
      {status === STATUS.LOADING && (
        <div className="card animate-in" style={{ textAlign: "center", padding: "var(--s10) var(--s8)" }}>
          <div style={{ marginBottom: "var(--s4)", color: "var(--text-muted)", fontSize: "var(--text-sm)" }}>
            <IconSparkles size={28} style={{ margin: "0 auto var(--s3)", color: "var(--primary)", display: "block" }} />
            <strong style={{ color: "var(--text)" }}>AI is evaluating the resume…</strong>
            <br />
            Reading qualifications, matching skills, and generating your report.
          </div>
          <div className="progress-track" style={{ maxWidth: 320, margin: "0 auto" }}>
            <div className="progress-fill" />
          </div>
          <p style={{ fontSize: "var(--text-xs)", color: "var(--text-subtle)", marginTop: "var(--s3)" }}>
            This usually takes 5–15 seconds
          </p>
        </div>
      )}

      {/* ── Results panel ─────────────────────────────── */}
      {status === STATUS.SUCCESS && result && (
        <div className="result-card animate-in">

          {/* Card header */}
          <div className="result-card-header">
            <div className="result-card-title">
              <IconCheck size={16} style={{ color: "var(--success)" }} />
              Evaluation Complete
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: "var(--s2)" }}>
              {score !== null && (
                <span className="badge badge-indigo">
                  Score: {score}/10
                </span>
              )}
              {badge && (
                <span className={`badge ${badge.cls}`}>
                  {badge.label}
                </span>
              )}
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={handleReset}
              >
                <IconRefreshCw size={13} />
                New evaluation
              </button>
            </div>
          </div>

          {/* Result text */}
          <pre className="result-pre">{result}</pre>

        </div>
      )}

      {/* ── Idle hint ─────────────────────────────────── */}
      {status === STATUS.IDLE && !result && (
        <div style={{
          textAlign: "center",
          padding: "var(--s8) 0",
          color: "var(--text-subtle)",
          fontSize: "var(--text-sm)",
        }}>
          Fill in the form above and click <strong style={{ color: "var(--text-muted)" }}>Evaluate Resume</strong> to see results here.
        </div>
      )}

    </div>
  );
}
