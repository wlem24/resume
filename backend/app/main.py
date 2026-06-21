# ============================================================
# backend/app/main.py — FastAPI Application Entry Point
# ============================================================
# This file:
#   1. Creates the FastAPI app instance
#   2. Configures CORS (so the React frontend can call the API)
#   3. Creates database tables on startup
#   4. Registers all routers (groups of related endpoints)
#
# FIX applied: routers/__init__.py re-exports each router as a
# plain APIRouter object (e.g. `auth` IS the router, not a module).
# Old code used `auth.router` which caused:
#   AttributeError: 'APIRouter' object has no attribute 'router'
# Fixed by using `auth` directly in include_router().
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import engine
from .models import Base
# routers/__init__.py exports each router as an APIRouter object directly
from .routers import auth, uploads, comments, jobs

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Full-stack FastAPI + React starter — auth, uploads, comments, and job descriptions.",
    version="1.0.0",
)

# ----------------------------------------------------------
# Database setup — runs once when the server starts
# ----------------------------------------------------------
# create_all() reads the SQLAlchemy models and creates any
# tables that don't already exist. It does NOT drop existing data.
Base.metadata.create_all(bind=engine)

# ----------------------------------------------------------
# CORS — must be added BEFORE registering routes
# ----------------------------------------------------------
# Without this, the browser blocks requests from localhost:5173
# (React) to localhost:8000 (FastAPI).
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # see config.py for the list
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------------
# Register routers
# ----------------------------------------------------------
# auth, uploads, comments, jobs are APIRouter instances (not modules)
# exported from routers/__init__.py
app.include_router(auth, prefix="/auth", tags=["Authentication"])
app.include_router(uploads, prefix="/uploads", tags=["Uploads"])
app.include_router(comments, prefix="/comments", tags=["Comments"])
app.include_router(jobs, prefix="/jobs", tags=["Jobs"])


# ----------------------------------------------------------
# Root health-check
# ----------------------------------------------------------
@app.get("/", tags=["Health"])
def root():
    """Confirms the API is online. Safe to call without a token."""
    return {"message": "FastAPI React Starter backend is running"}
