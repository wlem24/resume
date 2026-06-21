# ============================================================
# backend/app/main.py — FastAPI Application Entry Point
# ============================================================
# This file:
#   1. Creates the FastAPI app instance
#   2. Configures CORS (so the React frontend can call the API)
#   3. Creates database tables on startup
#   4. Registers all routers (groups of related endpoints)
#
# NOTE: The sys.path hack that used to be here was removed.
# llm.py and pdf_utils.py now live inside app/services/ as a
# proper package, so they are imported with relative imports.
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import engine
from .models import Base
from .routers import auth, uploads, comments, jobs, evaluate

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description=(
        "Full-stack FastAPI + React Starter — authentication, PDF uploads, "
        "comments, job descriptions, and AI-powered resume evaluation."
    ),
    version="2.0.0",
)

# ----------------------------------------------------------
# Database — auto-create tables on startup
# ----------------------------------------------------------
Base.metadata.create_all(bind=engine)

# ----------------------------------------------------------
# CORS — must be added BEFORE registering routes
# ----------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------------
# Routers
# ----------------------------------------------------------
app.include_router(auth,     prefix="/auth",     tags=["Authentication"])
app.include_router(uploads,  prefix="/uploads",  tags=["Uploads"])
app.include_router(comments, prefix="/comments", tags=["Comments"])
app.include_router(jobs,     prefix="/jobs",     tags=["Jobs"])
app.include_router(evaluate, prefix="/evaluate", tags=["Evaluation"])


@app.get("/", tags=["Health"])
def root():
    """Health check — confirms the API is online."""
    return {"message": "FastAPI React Starter backend is running"}
