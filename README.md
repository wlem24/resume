# FastAPI React Starter — with AI Resume Evaluator

A full-stack web application built with **FastAPI** (Python) and **React** (Vite). Covers JWT authentication, PDF file uploads, and AI-powered resume evaluation via the OpenAI API.

---

## Features

- **User Authentication** — Register, login, and logout with JWT tokens
- **Password Security** — bcrypt hashing; plain-text passwords are never stored
- **PDF File Uploads** — Upload and list PDF resumes per user (stored on disk)
- **Comments** — Post and retrieve personal comments
- **Job Descriptions** — Save and list job descriptions
- **AI Resume Evaluation** — Upload a resume PDF + paste a job description → get a structured AI evaluation (match score, strengths, skill gaps, recommendation)
- **Protected Routes** — All data endpoints require a valid JWT token
- **401 Auto-Logout** — Frontend automatically redirects to /login on 401 Unauthorized
- **Data Isolation** — Each user only sees their own data

---

## Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Backend framework | FastAPI | 0.115.0 |
| ASGI server | Uvicorn | 0.32.0 |
| Database ORM | SQLAlchemy | 2.0.30 |
| Database engine | SQLite | built-in |
| Password hashing | passlib + bcrypt | 1.7.4 |
| JWT tokens | python-jose | 3.3.0 |
| Settings | pydantic-settings | 2.2.0 |
| Schema validation | Pydantic v2 | 2.13.4 |
| AI integration | OpenAI SDK | 2.x |
| PDF extraction | pypdf | 6.x |
| Frontend framework | React | 18.3.1 |
| Build tool | Vite | 5.4.0 |
| HTTP client | Axios | 1.5.1 |
| Routing | React Router | 6.14.2 |

---

## Folder Structure

```
starter/
│
├── backend/                          ← FastAPI application
│   ├── app/
│   │   ├── main.py                   ← Entry point, CORS, router registration, sys.path fix
│   │   ├── config.py                 ← Settings (reads .env)
│   │   ├── database.py               ← SQLite engine + get_db()
│   │   ├── models.py                 ← SQLAlchemy: User, Upload, Comment, JobDescription
│   │   ├── schemas.py                ← Pydantic schemas (incl. EvaluateResponse)
│   │   ├── crud.py                   ← DB query functions
│   │   ├── auth_utils.py             ← JWT, bcrypt, get_current_user dependency
│   │   └── routers/
│   │       ├── __init__.py           ← Re-exports all routers
│   │       ├── auth.py               ← /auth/register, /auth/login, /auth/me
│   │       ├── uploads.py            ← /uploads/ (PDF upload + list)
│   │       ├── comments.py           ← /comments/ (post + list)
│   │       ├── jobs.py               ← /jobs/ (post + list)
│   │       └── evaluate.py           ← /evaluate/ (AI resume evaluation) ← NEW
│   ├── llm.py                        ← OpenAI integration (evaluate_resume) ← NEW
│   ├── pdf_utils.py                  ← PDF text extraction (extract_pdf_text) ← NEW
│   ├── uploads/                      ← Uploaded PDF files (gitignored)
│   ├── backend.db                    ← SQLite database (auto-created, gitignored)
│   ├── requirements.txt              ← Python dependencies
│   ├── .env                          ← Local secrets (gitignored — copy from .env.example)
│   └── .env.example                  ← Template for environment variables
│
├── frontend/                         ← React application
│   ├── src/
│   │   ├── App.jsx                   ← Router + ProtectedRoute + Navigation
│   │   ├── main.jsx                  ← React entry point
│   │   ├── index.css                 ← Global styles
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx         ← Login form
│   │   │   ├── RegisterPage.jsx      ← Registration form
│   │   │   ├── DashboardPage.jsx     ← File uploads, comments, job descriptions
│   │   │   └── EvaluatorPage.jsx     ← AI Resume Evaluator page ← NEW
│   │   └── services/
│   │       ├── api.js                ← Axios instance, JWT interceptor, 401 auto-logout
│   │       ├── auth.js               ← register, login, logout, getToken
│   │       └── evaluator.js          ← evaluateResume(file, jobDesc, prompt) ← NEW
│   ├── vite.config.js                ← Port 5173, proxy /api → localhost:8000
│   ├── package.json
│   └── .env.example
│
├── README.md
└── package.json                      ← Workspace scripts
```

---

## Environment Variables

### `backend/.env`

```dotenv
# Application
APP_NAME=FastAPI React Starter

# Security — CHANGE THIS before deploying
# Generate: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=change-me-to-a-long-random-string

# JWT token lifetime (minutes)
ACCESS_TOKEN_EXPIRE_MINUTES=60

# OpenAI — required for /evaluate/ endpoint
# Get your key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-key-here

# Optional: override the model (default: gpt-4o-mini)
# OPENAI_MODEL=gpt-4o-mini
```

### `frontend/.env`

```dotenv
# Leave unset in development — Vite proxy handles routing to localhost:8000
# Set only for production deployments:
# VITE_API_URL=https://your-api-domain.com
```

---

## Installation

### Prerequisites

- **Python** 3.12 or higher
- **Node.js** 18 or higher
- **npm** 9 or higher
- **OpenAI API key** (for the evaluate feature)

### Setup

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd starter

# 2. Backend
cd backend
python -m venv venv
# Windows:   venv\Scripts\activate
# macOS/Lin: source venv/bin/activate
pip install -r requirements.txt

# 3. Create backend/.env
copy .env.example .env        # Windows
cp .env.example .env          # macOS/Linux
# → Edit .env and set SECRET_KEY and OPENAI_API_KEY

# 4. Frontend
cd ../frontend
npm install
```

---

## Running the Project

### Option A — Two terminals

**Terminal 1 — Backend (from `backend/`):**
```bash
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — Frontend (from `frontend/`):**
```bash
npm run dev
```

### Option B — Workspace scripts (from project root)

```bash
npm run backend   # starts uvicorn on port 8000
npm run frontend  # starts Vite on port 5173
```

Then open:
- **App**: http://localhost:5173
- **Swagger UI**: http://localhost:8000/docs

---

## Authentication Flow

```
1. POST /auth/register  { name, email, password }
   → Password hashed with bcrypt
   → User stored in SQLite
   → Returns { id, name, email, role }

2. POST /auth/login  { email, password }
   → Password verified against bcrypt hash
   → JWT token created (HS256, 60-min expiry)
   → Returns { access_token, token_type: "bearer" }

3. Frontend stores token:
   localStorage.setItem("token", access_token)

4. Every API request:
   Authorization: Bearer <token>   (attached by Axios interceptor)

5. Backend validates token:
   get_current_user() decodes JWT → looks up user → injects into handler

6. On token expiry (401):
   Axios response interceptor clears localStorage and redirects to /login
```

---

## OpenAI Integration

### File: `backend/llm.py`

```python
evaluate_resume(job_description, resume_text, prompt="") -> str
```

- Reads `OPENAI_API_KEY` from `backend/.env` via `python-dotenv`
- Uses model `gpt-4o-mini` by default (override with `OPENAI_MODEL`)
- System prompt instructs the AI to return a six-section evaluation
- Handles: missing key (ValueError), timeout, connection error, API error

### AI Output Format (six sections)

```
1. Match Score (0-10)
2. Key Strengths
3. Skill Gaps
4. Missing Requirements
5. Recommendation (HIRE / MAYBE / PASS)
6. Interview Readiness
```

---

## PDF Processing

### File: `backend/pdf_utils.py`

```python
extract_pdf_text(file_bytes: bytes) -> str
```

- Uses `pypdf` to extract text from all pages
- Raises `ValueError` for: empty file, corrupted PDF, image-only PDF
- Returns clean concatenated text ready for the OpenAI prompt

---

## API Endpoints

### Health

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | No | Health check |

### Authentication

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Create account |
| POST | `/auth/login` | No | Login → JWT |
| GET | `/auth/me` | Yes | Current user profile |

### Uploads

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/uploads/` | Yes | Upload PDF (multipart) |
| GET | `/uploads/` | Yes | List user's uploads |

### Comments

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/comments/` | Yes | Post comment |
| GET | `/comments/` | Yes | List comments |

### Job Descriptions

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/jobs/` | Yes | Save job description |
| GET | `/jobs/` | Yes | List job descriptions |

### Evaluation (NEW)

| Method | Path | Auth | Body | Description |
|--------|------|------|------|-------------|
| POST | `/evaluate/` | Yes | multipart/form-data | AI resume evaluation |

**`POST /evaluate/` request body (multipart/form-data):**
```
job_description  string   required  — job description text
prompt           string   optional  — extra instructions for the AI
resume           file     required  — PDF resume file
```

**Error codes from `/evaluate/`:**
| Code | Meaning |
|------|---------|
| 401 | Missing or invalid JWT token |
| 400 | File is not a PDF, or is empty |
| 422 | PDF could not be parsed (corrupted, image-only) |
| 503 | OPENAI_API_KEY not configured |
| 502 | OpenAI API error (network, timeout, quota) |

---

## Testing

### Quick smoke test

```bash
# From project root (venv active):
python -W ignore tests_phase7.py
```

Expected output: `PASSED: 48 / FAILED: 0 / TOTAL: 48`

### Manual curl tests

**Register:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","email":"alice@example.com","password":"mypassword"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"mypassword"}'
# Copy the access_token from the response
```

**Evaluate Resume:**
```bash
curl -X POST http://localhost:8000/evaluate/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -F "job_description=Senior Python Developer with 5+ years FastAPI experience" \
  -F "prompt=Focus on backend skills" \
  -F "resume=@/path/to/resume.pdf"
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `OPENAI_API_KEY is not configured` | Create `backend/.env` and set `OPENAI_API_KEY=sk-...` |
| `Could not connect to OpenAI API` | Check your internet connection; verify the key has credits |
| `No text could be extracted from the PDF` | Upload a text-based PDF (not a scanned image) |
| `Only PDF files are accepted` | Ensure your resume is a `.pdf` file |
| Backend crashes on startup | Run `pip install -r requirements.txt` inside `backend/` |
| CORS errors in browser | Ensure backend runs on port 8000 and frontend on port 5173 |
| `orm_mode` warning | Already fixed — all schemas use `from_attributes=True` |
| `asyncio.iscoroutinefunction deprecated` | Known FastAPI 0.115 + Python 3.14 issue; app works correctly |
| Token expired — stuck on dashboard | Fixed — 401 auto-logout redirects to /login |
| `Extra inputs not permitted` | Fixed — `config.py` uses `extra="ignore"` |

---

## Future Improvements

- [ ] Stream the OpenAI response (SSE/WebSocket) instead of waiting for full completion
- [ ] Support DOCX resume uploads (via `python-docx`)
- [ ] Save evaluation results to the database for history
- [ ] Add DELETE endpoints for uploads, comments, and job descriptions
- [ ] Add a file download endpoint for stored PDFs
- [ ] Set up Alembic for proper database migrations
- [ ] Add pagination to list endpoints
- [ ] Add user profile update endpoint
- [ ] Write a full pytest suite with database fixtures
- [ ] Containerize with Docker / docker-compose
