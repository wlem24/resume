# Project Structure

This document describes the cleaned and reorganized project layout after the Phase 8 architecture review.

---

## Full Tree

```
starter/                          ← Project root
│
├── backend/                      ← FastAPI production backend
│   ├── app/                      ← Python package (uvicorn app.main:app)
│   │   ├── __init__.py
│   │   ├── main.py               ← Entry point: CORS, DB init, router registration
│   │   ├── config.py             ← pydantic-settings (reads backend/.env)
│   │   ├── database.py           ← SQLAlchemy engine, SessionLocal, Base, get_db()
│   │   ├── models.py             ← ORM models: User, Upload, Comment, JobDescription
│   │   ├── schemas.py            ← Pydantic schemas for all request/response shapes
│   │   ├── crud.py               ← DB query functions (no raw SQL)
│   │   ├── auth_utils.py         ← JWT encode/decode, bcrypt, get_current_user()
│   │   │
│   │   ├── routers/              ← Route handlers (one file per feature)
│   │   │   ├── __init__.py       ← Re-exports all routers as APIRouter objects
│   │   │   ├── auth.py           ← POST /auth/register, /auth/login, GET /auth/me
│   │   │   ├── uploads.py        ← POST /uploads/, GET /uploads/
│   │   │   ├── comments.py       ← POST /comments/, GET /comments/
│   │   │   ├── jobs.py           ← POST /jobs/, GET /jobs/
│   │   │   └── evaluate.py       ← POST /evaluate/ (PDF + AI evaluation)
│   │   │
│   │   ├── services/             ← External service integrations
│   │   │   ├── __init__.py
│   │   │   ├── llm.py            ← OpenAI API: evaluate_resume()
│   │   │   └── pdf_utils.py      ← pypdf: extract_pdf_text()
│   │   │
│   │   └── utils/                ← Shared utilities (placeholder for future helpers)
│   │       └── __init__.py
│   │
│   ├── uploads/                  ← Uploaded PDF files (gitignored)
│   ├── backend.db                ← SQLite database (gitignored, auto-created)
│   ├── .env                      ← Secrets: SECRET_KEY, OPENAI_API_KEY (gitignored)
│   ├── .env.example              ← Template showing required env vars
│   ├── .gitignore                ← Ignores: __pycache__, *.db, uploads/, .env
│   └── requirements.txt          ← Python dependencies
│
├── frontend/                     ← React + Vite SPA
│   ├── src/
│   │   ├── App.jsx               ← Router, ProtectedRoute, navigation bar
│   │   ├── main.jsx              ← React entry point
│   │   ├── index.css             ← Global styles (card-based design system)
│   │   │
│   │   ├── pages/                ← One file per route/screen
│   │   │   ├── LoginPage.jsx     ← /login
│   │   │   ├── RegisterPage.jsx  ← /register
│   │   │   ├── DashboardPage.jsx ← /dashboard (uploads, comments, jobs)
│   │   │   └── EvaluatorPage.jsx ← /evaluate (AI resume evaluator)
│   │   │
│   │   ├── services/             ← API call functions (axios wrappers)
│   │   │   ├── api.js            ← Axios instance, JWT interceptor, 401 auto-logout
│   │   │   ├── auth.js           ← register(), login(), getCurrentUser(), logout()
│   │   │   └── evaluator.js      ← evaluateResume() → POST /evaluate/
│   │   │
│   │   ├── components/           ← Reusable UI components (add here as project grows)
│   │   ├── hooks/                ← Custom React hooks (e.g. useAuth, useFetch)
│   │   ├── contexts/             ← React context providers (e.g. AuthContext)
│   │   ├── layouts/              ← Page layout wrappers
│   │   ├── assets/               ← Images, icons, fonts
│   │   └── utils/                ← Pure utility functions
│   │
│   ├── index.html                ← Vite HTML entry point
│   ├── vite.config.js            ← Vite config: port 5173, proxy /api → localhost:8000
│   ├── package.json              ← Frontend dependencies
│   ├── package-lock.json
│   ├── .env.example              ← VITE_API_URL template
│   └── .gitignore                ← Ignores: node_modules, dist, .env
│
├── tests/                        ← Backend test suite
│   ├── __init__.py
│   └── test_backend.py           ← 48 tests: auth, PDF, evaluate endpoint, LLM
│
├── prototype/                    ← Learning exercises (Weeks 1–4)
│   ├── main.py                   ← In-memory FastAPI prototype
│   ├── auth_utils.py             ← Auth using dict store (no DB)
│   ├── schemas.py                ← Pydantic models for prototype
│   ├── store.py                  ← In-memory user dictionary
│   ├── config.py                 ← pydantic-settings for prototype
│   ├── requirements.txt          ← Minimal deps (no SQLAlchemy)
│   ├── routers/                  ← Prototype router shims
│   │   ├── auth.py
│   │   └── evaluate.py           ← Placeholder evaluate (no AI)
│   └── README.md                 ← Explains what this folder is
│
├── .env                          ← Root env (legacy, not used by active backend)
├── .gitignore                    ← Root gitignore
├── README.md                     ← Main project documentation
├── PROJECT_STRUCTURE.md          ← This file
└── package.json                  ← Workspace scripts: npm run backend/frontend
```

---

## What Changed (Cleanup Summary)

### Files Deleted

| File | Reason |
|------|--------|
| `Untitled-1.sqlite3-query` | IDE temp artifact — never referenced |
| `lesson9.db` | Lesson 9 SQLite leftover — orphaned |
| `test.db` | Stale test artifact — not gitignored |
| `frontend/public/index.html` | Duplicate — Vite uses `frontend/index.html`, not `public/` |
| `backend/__init__.py` | Empty file that falsely made `backend/` look like a Python package |
| `backend/__pycache__/` | Stale bytecode |
| `__pycache__/` (root) | Stale bytecode |

### Files Moved

| From | To | Reason |
|------|----|--------|
| `backend/llm.py` | `backend/app/services/llm.py` | Proper package location; enables clean relative imports |
| `backend/pdf_utils.py` | `backend/app/services/pdf_utils.py` | Same — part of the `app` package now |
| `auth_utils.py` (root) | `prototype/auth_utils.py` | Prototype code — not the production backend |
| `config.py` (root) | `prototype/config.py` | Same |
| `main.py` (root) | `prototype/main.py` | Same |
| `requirements.txt` (root) | `prototype/requirements.txt` | Same |
| `schemas.py` (root) | `prototype/schemas.py` | Same |
| `store.py` (root) | `prototype/store.py` | Same |
| `routers/` (root) | `prototype/routers/` | Same |
| `tests_phase7.py` | `tests/test_backend.py` | Proper test directory with correct name |

### Imports Updated

| File | Change |
|------|--------|
| `backend/app/routers/evaluate.py` | `from llm import ...` → `from ..services.llm import ...` |
| `backend/app/routers/evaluate.py` | `from pdf_utils import ...` → `from ..services.pdf_utils import ...` |
| `backend/app/main.py` | Removed `sys.path.insert` hack (no longer needed) |
| `backend/app/services/llm.py` | Updated `.env` path: `parent` → `parents[2]` |
| `tests/test_backend.py` | Updated `sys.path` and import paths for new locations |

### New Files Created

| File | Purpose |
|------|---------|
| `backend/app/services/__init__.py` | Services package marker |
| `backend/app/services/llm.py` | Moved OpenAI integration |
| `backend/app/services/pdf_utils.py` | Moved PDF extraction |
| `backend/app/utils/__init__.py` | Utilities package (placeholder) |
| `tests/__init__.py` | Test package marker |
| `tests/test_backend.py` | Moved + updated test suite |
| `prototype/README.md` | Documents what the prototype folder is |
| `frontend/src/components/.gitkeep` | Standard React folder scaffold |
| `frontend/src/hooks/.gitkeep` | Standard React folder scaffold |
| `frontend/src/contexts/.gitkeep` | Standard React folder scaffold |
| `frontend/src/layouts/.gitkeep` | Standard React folder scaffold |
| `frontend/src/assets/.gitkeep` | Standard React folder scaffold |
| `frontend/src/utils/.gitkeep` | Standard React folder scaffold |
| `PROJECT_STRUCTURE.md` | This file |

---

## Architecture Improvement: sys.path Hack Removed

**Before** — `backend/app/main.py` had:
```python
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_BACKEND_ROOT))  # hack to find backend/llm.py
```

And `backend/app/routers/evaluate.py` had:
```python
from llm import evaluate_resume       # top-level import, required sys.path hack
from pdf_utils import extract_pdf_text
```

**After** — clean relative imports, no sys.path manipulation:
```python
from ..services.llm import evaluate_resume
from ..services.pdf_utils import extract_pdf_text
```

---

## How to Run

```bash
# Terminal 1 — Backend (from backend/ folder)
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend (from frontend/ folder)
npm run dev

# Tests (from project root)
python -W ignore tests/test_backend.py
```

Or use the workspace scripts:
```bash
npm run backend    # starts uvicorn
npm run frontend   # starts Vite
```

---

## Remaining Warnings

| Warning | Notes |
|---------|-------|
| `asyncio.iscoroutinefunction is deprecated` | From FastAPI 0.115.0 internals on Python 3.14. App works correctly; fix requires FastAPI upgrade. |
| `OpenAI 429 insufficient_quota` | API key is valid but the account needs billing credits added at platform.openai.com/settings/organization/billing |
| `resume/` subfolder | Contains a separate git repo (archive). Not tracked by the outer repo (.gitignore excludes it). Kept for reference only. |
| Root `.env` | Contains legacy DB credentials from early lessons. Not used by the production backend (`backend/.env` is the active one). Consider deleting. |
