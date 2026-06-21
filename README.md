# FastAPI React Starter

A full-stack web application built with **FastAPI** (Python) on the backend and **React** (Vite) on the frontend. Designed as a learning project covering authentication, file uploads, and REST API design.

---

## Features

- **User Authentication** — Register, login, and logout with JWT tokens
- **Password Security** — bcrypt hashing; plain-text passwords are never stored
- **PDF File Uploads** — Upload and list PDF resumes per user
- **Comments** — Post and retrieve personal comments
- **Job Descriptions** — Save and list job descriptions for evaluation
- **Protected Routes** — All data endpoints require a valid JWT token
- **CORS Support** — Pre-configured for React on localhost:5173
- **Auto Logout** — Frontend automatically redirects to /login on 401 Unauthorized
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
| Schema validation | Pydantic | 2.13.4 |
| Frontend framework | React | 18.3.1 |
| Build tool | Vite | 5.4.0 |
| HTTP client | Axios | 1.5.1 |
| Routing | React Router | 6.14.2 |
| Language | Python 3.12+ / JavaScript ES2022 | — |

---

## Folder Structure

```
starter/
│
├── backend/                    ← FastAPI application
│   ├── app/
│   │   ├── main.py             ← App entry point, CORS, router registration
│   │   ├── config.py           ← Settings (reads .env file)
│   │   ├── database.py         ← SQLite engine, session factory, Base
│   │   ├── models.py           ← SQLAlchemy ORM models (User, Upload, Comment, Job)
│   │   ├── schemas.py          ← Pydantic request/response models
│   │   ├── crud.py             ← Database query functions
│   │   ├── auth_utils.py       ← JWT creation/validation, bcrypt helpers
│   │   └── routers/
│   │       ├── __init__.py     ← Exports all routers
│   │       ├── auth.py         ← /auth/register, /auth/login, /auth/me
│   │       ├── uploads.py      ← /uploads/ (POST PDF, GET list)
│   │       ├── comments.py     ← /comments/ (POST, GET list)
│   │       └── jobs.py         ← /jobs/ (POST, GET list)
│   ├── uploads/                ← Uploaded PDF files stored here (gitignored)
│   ├── backend.db              ← SQLite database (gitignored, auto-created)
│   ├── requirements.txt        ← Python dependencies
│   ├── .env                    ← Local config (gitignored — copy from .env.example)
│   └── .env.example            ← Template for environment variables
│
├── frontend/                   ← React application
│   ├── src/
│   │   ├── App.jsx             ← Root component, routing, ProtectedRoute
│   │   ├── main.jsx            ← React entry point
│   │   ├── index.css           ← Global styles
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx   ← Login form
│   │   │   ├── RegisterPage.jsx← Registration form
│   │   │   └── DashboardPage.jsx ← Main dashboard (uploads, comments, jobs)
│   │   └── services/
│   │       ├── api.js          ← Axios instance, JWT interceptor, 401 auto-logout
│   │       └── auth.js         ← register(), login(), logout(), getToken()
│   ├── index.html              ← HTML shell
│   ├── vite.config.js          ← Vite config, dev proxy to localhost:8000
│   ├── package.json            ← Node dependencies
│   ├── .env.example            ← Frontend env var template
│   └── .gitignore
│
├── package.json                ← Workspace scripts (npm run frontend / backend)
└── README.md                   ← This file
```

---

## Installation

### Prerequisites

- **Python** 3.12 or higher
- **Node.js** 18 or higher
- **npm** 9 or higher

### Clone the repository

```bash
git clone <your-repo-url>
cd starter
```

---

## Backend Setup

```bash
# 1. Move into the backend folder
cd backend

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. (Optional) Create your .env file
copy .env.example .env      # Windows
cp .env.example .env        # macOS/Linux
# Then edit .env and set SECRET_KEY to a long random string
```

---

## Frontend Setup

```bash
# From the project root
cd frontend

# Install Node dependencies
npm install
```

---

## Environment Variables

### Backend — `backend/.env`

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `FastAPI React Starter` | Shown in Swagger UI title |
| `SECRET_KEY` | `super-secret-key-change-me` | JWT signing key — **change before deploying** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | How long JWT tokens stay valid |
| `DATABASE_URL` | `sqlite:///./backend.db` | Database connection string |

Generate a secure key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Frontend — `frontend/.env`

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `/api` (proxied) | Backend URL for production deploys |

In development, leave `VITE_API_URL` unset — Vite proxies `/api/*` to `localhost:8000` automatically.

---

## Database Setup

No manual setup required. SQLAlchemy creates the SQLite database automatically when the backend starts.

The database file is created at: `backend/backend.db`

**Tables created automatically:**

| Table | Columns |
|-------|---------|
| `users` | id, name, email, hashed_password, role, created_at |
| `uploads` | id, filename, original_filename, content_type, owner_id, created_at |
| `comments` | id, text, owner_id, created_at |
| `job_descriptions` | id, title, description, owner_id, created_at |

---

## Authentication Flow

```
1. User registers:
   POST /auth/register  { name, email, password }
   → Password is hashed with bcrypt
   → User is stored in the database
   → Returns: { id, name, email, role }

2. User logs in:
   POST /auth/login  { email, password }
   → Password is verified against bcrypt hash
   → A JWT token is created (expires in 60 minutes)
   → Returns: { access_token, token_type: "bearer" }

3. Frontend stores the token:
   localStorage.setItem("token", access_token)

4. Authenticated requests:
   Every API call includes:  Authorization: Bearer <token>

5. Backend validates the token:
   get_current_user() decodes the JWT, extracts the email,
   looks up the user in the database, and injects the user
   object into the route handler.

6. Token expiry:
   When a 401 is returned, the frontend automatically
   clears the token and redirects to /login.
```

---

## API Endpoints

### Health

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | No | Health check — confirms server is running |

### Authentication

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Create a new user account |
| POST | `/auth/login` | No | Log in and receive a JWT token |
| GET | `/auth/me` | Yes | Get the current user's profile |

### Uploads

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/uploads/` | Yes | Upload a PDF file (multipart/form-data) |
| GET | `/uploads/` | Yes | List all uploads for the current user |

### Comments

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/comments/` | Yes | Post a new comment |
| GET | `/comments/` | Yes | List all comments for the current user |

### Job Descriptions

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/jobs/` | Yes | Save a job description |
| GET | `/jobs/` | Yes | List all job descriptions for the current user |

**Interactive API documentation** (Swagger UI): `http://localhost:8000/docs`

---

## Running the Project

### Option A — Separate terminals (recommended)

**Terminal 1 — Backend:**
```bash
cd backend
# Activate your virtual environment first
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

### Option B — From workspace root using npm scripts

```bash
# Terminal 1
npm run backend

# Terminal 2
npm run frontend
```

Then open your browser:
- **Frontend**: http://localhost:5173
- **Backend / Swagger**: http://localhost:8000/docs

---

## Testing

### Backend tests (Python)

```bash
# From the project root, with venv active:
pip install httpx        # required by FastAPI TestClient
python -W ignore -c "
import sys
sys.path.insert(0, 'backend')
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.get('/')
print('Status:', r.status_code, r.json())
"
```

### Manual API testing with curl

**Register:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "password": "mypassword"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "mypassword"}'
```

**Get current user (replace TOKEN with your JWT):**
```bash
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer TOKEN"
```

**Upload a PDF:**
```bash
curl -X POST http://localhost:8000/uploads/ \
  -H "Authorization: Bearer TOKEN" \
  -F "title=My Resume" \
  -F "file=@/path/to/resume.pdf"
```

### Swagger UI testing

1. Go to `http://localhost:8000/docs`
2. Use **POST /auth/register** to create an account
3. Use **POST /auth/login** to get a token
4. Click **Authorize** (top right) → enter `Bearer <your_token>`
5. All protected endpoints now work

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: pydantic_settings` | Run `pip install -r backend/requirements.txt` |
| `ModuleNotFoundError: email_validator` | Run `pip install pydantic[email]` |
| `ValidationError: Extra inputs not permitted` | Upgrade to latest code — `config.py` now has `extra="ignore"` |
| `AttributeError: 'APIRouter' has no attribute 'router'` | Fixed — `main.py` now uses routers directly |
| `orm_mode has been renamed` warning | Fixed — schemas now use `model_config = ConfigDict(from_attributes=True)` |
| `datetime.utcnow is deprecated` warning | Fixed — models and auth use `datetime.now(timezone.utc)` |
| CORS error in browser | Ensure backend is on port 8000 and frontend on 5173 |
| `asyncio.iscoroutinefunction is deprecated` | Known FastAPI 0.115.0 + Python 3.14 issue; app functions correctly |
| Frontend shows "Unable to load dashboard" | Token may be expired — log out and log back in |
| Database locked | Only one uvicorn process should be running; kill duplicate instances |
| Uploaded file not found | The backend saves files to `backend/uploads/` relative to the backend folder |

---

## Future Improvements

- [ ] Add DELETE endpoints for uploads, comments, and job descriptions
- [ ] Add a file download endpoint (`GET /uploads/{id}/file`)
- [ ] Replace the in-memory evaluate route with a real AI integration (e.g. Claude API)
- [ ] Add Alembic for proper database migrations
- [ ] Add pagination to list endpoints (`skip` / `limit` query params)
- [ ] Add user profile update endpoint (`PATCH /auth/me`)
- [ ] Use React Context (AuthProvider) for global auth state instead of raw localStorage
- [ ] Add input sanitization and rate limiting
- [ ] Write a proper pytest test suite
- [ ] Containerize with Docker / docker-compose

---

## Project Notes

This project was built as a learning exercise covering:
- FastAPI application structure (routers, dependencies, middleware)
- SQLAlchemy ORM (models, relationships, sessions)
- JWT-based authentication flow
- React SPA with protected routing
- Axios HTTP client with interceptors
- Vite development proxy configuration

The `resume/` subfolder contains an earlier iteration of the project (separate git repository) — it is reference/archive code and is not part of the running application.
