import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import api from "../services/api";
import {
  IconFileText, IconMessageSquare, IconBriefcase,
  IconUpload, IconZap, IconAlertCircle, IconClock,
  IconCheck,
} from "../components/ui/Icons";

// ── Helper: format relative time ────────────────────────
function timeAgo(dateStr) {
  const diff = (Date.now() - new Date(dateStr).getTime()) / 1000;
  if (diff < 60)    return "just now";
  if (diff < 3600)  return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

// ── Stat card ────────────────────────────────────────────
function StatCard({ icon, iconClass, value, label }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${iconClass}`}>{icon}</div>
      <div>
        <div className="stat-value">{value}</div>
        <div className="stat-label">{label}</div>
      </div>
    </div>
  );
}

// ── Empty state ──────────────────────────────────────────
function EmptyState({ icon, text }) {
  return (
    <div className="empty-state">
      <div className="empty-icon">{icon}</div>
      <p className="empty-text">{text}</p>
    </div>
  );
}

// ── Section wrapper ──────────────────────────────────────
function Section({ title, count, children }) {
  return (
    <div className="card mb-6">
      <div className="section-header">
        <span className="section-title">{title}</span>
        {count !== undefined && (
          <span className="section-count">{count}</span>
        )}
      </div>
      {children}
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();

  const [uploads,  setUploads]  = useState([]);
  const [comments, setComments] = useState([]);
  const [jobs,     setJobs]     = useState([]);
  const [loading,  setLoading]  = useState(true);
  const [error,    setError]    = useState("");

  // Form state
  const [commentText,    setCommentText]    = useState("");
  const [jobTitle,       setJobTitle]       = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [uploadTitle,    setUploadTitle]    = useState("");
  const [uploadFile,     setUploadFile]     = useState(null);
  const [submitting, setSubmitting]         = useState("");   // which form is submitting

  // ── Fetch all data ─────────────────────────────────────
  async function fetchData() {
    try {
      const [u, c, j] = await Promise.all([
        api.get("/uploads/"),
        api.get("/comments/"),
        api.get("/jobs/"),
      ]);
      setUploads(u.data);
      setComments(c.data);
      setJobs(j.data);
    } catch {
      setError("Unable to load dashboard data. Please refresh the page.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { fetchData(); }, []);

  // ── Handlers — all preserve original API calls ─────────
  async function handleUpload(e) {
    e.preventDefault();
    if (!uploadFile) { setError("Please select a PDF file first."); return; }
    setSubmitting("upload");
    setError("");
    const formData = new FormData();
    formData.append("title", uploadTitle || "PDF File");
    formData.append("file", uploadFile);
    try {
      await api.post("/uploads/", formData, { headers: { "Content-Type": "multipart/form-data" } });
      setUploadTitle("");
      setUploadFile(null);
      await fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Upload failed. Please use a PDF file.");
    } finally {
      setSubmitting("");
    }
  }

  async function handleComment(e) {
    e.preventDefault();
    if (!commentText.trim()) return;
    setSubmitting("comment");
    try {
      await api.post("/comments/", { text: commentText });
      setCommentText("");
      await fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Unable to save comment.");
    } finally {
      setSubmitting("");
    }
  }

  async function handleJob(e) {
    e.preventDefault();
    if (!jobTitle || !jobDescription) return;
    setSubmitting("job");
    try {
      await api.post("/jobs/", { title: jobTitle, description: jobDescription });
      setJobTitle("");
      setJobDescription("");
      await fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Unable to save job description.");
    } finally {
      setSubmitting("");
    }
  }

  // ── Loading skeleton ───────────────────────────────────
  if (loading) {
    return (
      <div className="page-content">
        <div style={{ display: "flex", flexDirection: "column", gap: "var(--s4)", animation: "pulse 1.5s ease-in-out infinite" }}>
          {[...Array(3)].map((_, i) => (
            <div key={i} className="card" style={{ height: 100, background: "var(--surface-2)" }} />
          ))}
        </div>
      </div>
    );
  }

  const greeting = (() => {
    const h = new Date().getHours();
    if (h < 12) return "Good morning";
    if (h < 17) return "Good afternoon";
    return "Good evening";
  })();

  return (
    <div className="page-content animate-in">

      {/* ── Welcome banner ──────────────────────────── */}
      <div className="welcome-banner mb-6">
        <div>
          <h1 className="welcome-title">
            {greeting}, {user?.name?.split(" ")[0] || "there"} 👋
          </h1>
          <p className="welcome-sub">{user?.email} · {user?.role}</p>
        </div>
        <Link to="/evaluate" className="btn btn-primary" style={{ flexShrink: 0 }}>
          <IconZap size={16} />
          Evaluate Resume
        </Link>
      </div>

      {/* ── Error alert ─────────────────────────────── */}
      {error && (
        <div className="alert alert-error mb-6">
          <IconAlertCircle size={16} />
          {error}
        </div>
      )}

      {/* ── Stats row ───────────────────────────────── */}
      <div className="stats-grid">
        <StatCard
          icon={<IconFileText size={22} />}
          iconClass="stat-icon-rose"
          value={uploads.length}
          label="Uploaded PDFs"
        />
        <StatCard
          icon={<IconMessageSquare size={22} />}
          iconClass="stat-icon-indigo"
          value={comments.length}
          label="Comments saved"
        />
        <StatCard
          icon={<IconBriefcase size={22} />}
          iconClass="stat-icon-emerald"
          value={jobs.length}
          label="Job descriptions"
        />
      </div>

      {/* ── Upload PDF section ──────────────────────── */}
      <Section title="Upload PDF Resume" count={uploads.length}>

        {/* Form */}
        <form onSubmit={handleUpload} style={{ marginBottom: "var(--s5)" }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "var(--s3)" }}>
            <div className="field" style={{ marginBottom: 0 }}>
              <label className="field-label" htmlFor="upload-title">Title</label>
              <input
                id="upload-title"
                className="field-input"
                value={uploadTitle}
                onChange={(e) => setUploadTitle(e.target.value)}
                placeholder="e.g. Software Engineer Resume"
              />
            </div>
            <div className="field" style={{ marginBottom: 0 }}>
              <label className="field-label" htmlFor="upload-file">PDF File</label>
              <input
                id="upload-file"
                type="file"
                accept="application/pdf"
                className="field-input"
                onChange={(e) => setUploadFile(e.target.files?.[0] ?? null)}
                style={{ paddingTop: 7 }}
              />
            </div>
          </div>
          {uploadFile && (
            <p style={{ fontSize: "var(--text-xs)", color: "var(--success)", marginTop: "var(--s2)", display: "flex", alignItems: "center", gap: "var(--s1)" }}>
              <IconCheck size={12} /> {uploadFile.name} selected
            </p>
          )}
          <button
            type="submit"
            className="btn btn-primary btn-sm"
            disabled={submitting === "upload"}
            style={{ marginTop: "var(--s3)" }}
          >
            {submitting === "upload" ? <><span className="spinner" />Uploading...</> : <><IconUpload size={14} />Upload PDF</>}
          </button>
        </form>

        {/* Uploaded PDFs list */}
        {uploads.length === 0 ? (
          <EmptyState icon={<IconFileText size={22} />} text="No PDFs uploaded yet" />
        ) : (
          <div className="item-list">
            {uploads.map((item) => (
              <div key={item.id} className="item-row">
                <div className="item-icon item-icon-pdf">
                  <IconFileText size={16} />
                </div>
                <div className="item-main">
                  <div className="item-name">{item.original_filename}</div>
                  <div className="item-desc">{item.filename}</div>
                </div>
                <div className="item-time">
                  <IconClock size={11} style={{ display: "inline", marginRight: 3 }} />
                  {timeAgo(item.created_at)}
                </div>
              </div>
            ))}
          </div>
        )}
      </Section>

      {/* ── Comments section ────────────────────────── */}
      <Section title="Notes & Comments" count={comments.length}>
        <form onSubmit={handleComment} style={{ marginBottom: "var(--s5)" }}>
          <div className="field" style={{ marginBottom: "var(--s2)" }}>
            <label className="field-label" htmlFor="comment-text">Add a note</label>
            <textarea
              id="comment-text"
              className="field-textarea"
              rows={2}
              value={commentText}
              onChange={(e) => setCommentText(e.target.value)}
              placeholder="Write a note about a candidate, interview, or evaluation..."
            />
          </div>
          <button
            type="submit"
            className="btn btn-secondary btn-sm"
            disabled={submitting === "comment" || !commentText.trim()}
          >
            {submitting === "comment" ? <><span className="spinner spinner-primary" />Saving...</> : "Save note"}
          </button>
        </form>

        {comments.length === 0 ? (
          <EmptyState icon={<IconMessageSquare size={22} />} text="No notes yet" />
        ) : (
          <div className="item-list">
            {comments.map((item) => (
              <div key={item.id} className="item-row">
                <div className="item-icon item-icon-comment">
                  <IconMessageSquare size={16} />
                </div>
                <div className="item-main">
                  <div className="item-name" style={{ whiteSpace: "normal", fontWeight: 400 }}>
                    {item.text}
                  </div>
                </div>
                <div className="item-time">{timeAgo(item.created_at)}</div>
              </div>
            ))}
          </div>
        )}
      </Section>

      {/* ── Job descriptions section ─────────────────── */}
      <Section title="Job Descriptions" count={jobs.length}>
        <form onSubmit={handleJob} style={{ marginBottom: "var(--s5)" }}>
          <div className="field">
            <label className="field-label" htmlFor="job-title">Job title</label>
            <input
              id="job-title"
              className="field-input"
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
              placeholder="e.g. Senior Python Developer"
              required
            />
          </div>
          <div className="field" style={{ marginBottom: "var(--s2)" }}>
            <label className="field-label" htmlFor="job-desc">Description</label>
            <textarea
              id="job-desc"
              className="field-textarea"
              rows={4}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the full job description including requirements and responsibilities..."
              required
            />
          </div>
          <button
            type="submit"
            className="btn btn-secondary btn-sm"
            disabled={submitting === "job" || !jobTitle || !jobDescription}
          >
            {submitting === "job" ? <><span className="spinner spinner-primary" />Saving...</> : "Save job description"}
          </button>
        </form>

        {jobs.length === 0 ? (
          <EmptyState icon={<IconBriefcase size={22} />} text="No job descriptions saved yet" />
        ) : (
          <div className="item-list">
            {jobs.map((item) => (
              <div key={item.id} className="item-row">
                <div className="item-icon item-icon-job">
                  <IconBriefcase size={16} />
                </div>
                <div className="item-main">
                  <div className="item-name">{item.title}</div>
                  <div className="item-desc">
                    {item.description.length > 120
                      ? item.description.slice(0, 120) + "…"
                      : item.description}
                  </div>
                </div>
                <div className="item-time">{timeAgo(item.created_at)}</div>
              </div>
            ))}
          </div>
        )}
      </Section>

    </div>
  );
}
