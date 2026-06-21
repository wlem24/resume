# Prototype — Learning Exercises

This folder contains the early-stage, **in-memory** prototype of the application built during the initial learning phases (Weeks 1–4 of the bootcamp).

## What's here

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app with in-memory evaluate and auth routes |
| `auth_utils.py` | JWT + bcrypt authentication using an in-memory dict store |
| `schemas.py` | Pydantic request/response models |
| `store.py` | In-memory user dictionary (no database) |
| `config.py` | pydantic-settings configuration loader |
| `requirements.txt` | Minimal requirements (no SQLAlchemy) |
| `routers/auth.py` | Re-export shim for auth router |
| `routers/evaluate.py` | Placeholder evaluate endpoint (no AI) |

## How to run (optional)

```bash
cd prototype
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

## Why kept

These files preserve the learning history. The **production app** lives in `backend/` + `frontend/`.
Do not import from this directory in production code.
