import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import { getCurrentUser, logout } from "../services/auth";

export default function DashboardPage() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [uploads, setUploads] = useState([]);
  const [comments, setComments] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [error, setError] = useState("");
  const [commentText, setCommentText] = useState("");
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadFile, setUploadFile] = useState(null);

  async function fetchData() {
    try {
      const userResult = await getCurrentUser();
      setUser(userResult.data);

      const [uploadResult, commentResult, jobResult] = await Promise.all([
        api.get("/uploads/"),
        api.get("/comments/"),
        api.get("/jobs/"),
      ]);
      setUploads(uploadResult.data);
      setComments(commentResult.data);
      setJobs(jobResult.data);
    } catch (err) {
      console.error(err);
      setError("Unable to load dashboard data. Please login again.");
    }
  }

  useEffect(() => {
    fetchData();
  }, []);

  async function handleUpload(event) {
    event.preventDefault();
    if (!uploadFile) {
      setError("Please select a PDF file first.");
      return;
    }

    const formData = new FormData();
    formData.append("title", uploadTitle || "PDF File");
    formData.append("file", uploadFile);

    try {
      await api.post("/uploads/", formData, { headers: { "Content-Type": "multipart/form-data" } });
      setUploadTitle("");
      setUploadFile(null);
      fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Upload failed. Please use a PDF file.");
    }
  }

  async function handleComment(event) {
    event.preventDefault();
    if (!commentText) return;

    try {
      await api.post("/comments/", { text: commentText });
      setCommentText("");
      fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Unable to save comment.");
    }
  }

  async function handleJob(event) {
    event.preventDefault();
    if (!jobTitle || !jobDescription) return;

    try {
      await api.post("/jobs/", { title: jobTitle, description: jobDescription });
      setJobTitle("");
      setJobDescription("");
      fetchData();
    } catch (err) {
      setError(err?.response?.data?.detail || "Unable to save job description.");
    }
  }

  if (!user) {
    return <div className="card"><p>Loading dashboard...</p></div>;
  }

  return (
    <div>
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h2>Welcome, {user.name}</h2>
            <p>{user.email}</p>
          </div>
          <button onClick={() => { logout(); navigate("/login"); }}>Sign out</button>
        </div>
      </div>

      {error && <div className="card"><p className="error">{error}</p></div>}

      <div className="card">
        <h2>Upload PDF</h2>
        <form onSubmit={handleUpload}>
          <div className="form-field">
            <label>Upload title</label>
            <input value={uploadTitle} onChange={(event) => setUploadTitle(event.target.value)} placeholder="Example: Resume PDF" />
          </div>
          <div className="form-field">
            <label>PDF file</label>
            <input type="file" accept="application/pdf" onChange={(event) => setUploadFile(event.target.files?.[0] ?? null)} />
          </div>
          <button type="submit">Upload PDF</button>
        </form>
      </div>

      <div className="card">
        <h2>Comments</h2>
        <form onSubmit={handleComment}>
          <div className="form-field">
            <label>Enter a comment</label>
            <textarea value={commentText} onChange={(event) => setCommentText(event.target.value)} rows={3} />
          </div>
          <button type="submit">Save Comment</button>
        </form>
        <ul className="item-list">
          {comments.map((item) => (
            <li key={item.id}>
              <strong>{new Date(item.created_at).toLocaleString()}</strong>
              <p>{item.text}</p>
            </li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2>Job Descriptions</h2>
        <form onSubmit={handleJob}>
          <div className="form-field">
            <label>Job title</label>
            <input value={jobTitle} onChange={(event) => setJobTitle(event.target.value)} required />
          </div>
          <div className="form-field">
            <label>Description</label>
            <textarea value={jobDescription} onChange={(event) => setJobDescription(event.target.value)} rows={4} required />
          </div>
          <button type="submit">Save Job Description</button>
        </form>
        <ul className="item-list">
          {jobs.map((item) => (
            <li key={item.id}>
              <strong>{item.title}</strong>
              <p>{item.description}</p>
              <small>{new Date(item.created_at).toLocaleString()}</small>
            </li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2>My Uploaded PDFs</h2>
        <ul className="item-list">
          {uploads.map((item) => (
            <li key={item.id}>
              <strong>{item.original_filename}</strong>
              <p>Saved file name: {item.filename}</p>
              <small>{new Date(item.created_at).toLocaleString()}</small>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
