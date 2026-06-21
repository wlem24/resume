# ============================================================
# main.py — FastAPI Application Entry Point
# ============================================================
# This file is the heart of the backend.
# It creates the FastAPI app, configures CORS, registers all
# routers, and defines the basic health-check routes.
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers — each file groups related endpoints together
from routers.auth import router as auth_router
from routers.evaluate import router as evaluate_router

# ----------------------------------------------------------
# Create the FastAPI application instance
# ----------------------------------------------------------
# title and description appear in the Swagger UI (/docs)
app = FastAPI(
    title="Resume Evaluator API",
    description="API for authenticating users and evaluating resumes against job descriptions.",
    version="1.0.0",
)

# ----------------------------------------------------------
# CORS — Cross-Origin Resource Sharing
# ----------------------------------------------------------
# Browsers block requests from one origin (e.g. localhost:5173)
# to a different origin (e.g. localhost:8000) unless the server
# explicitly allows it. This middleware adds the required headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",      # Vite dev server (primary)
        "http://127.0.0.1:5173",      # Vite dev server (alternate)
        "http://localhost:3000",      # Create-React-App dev server
        "http://127.0.0.1:3000",      # Create-React-App (alternate)
    ],
    allow_credentials=True,           # Allow cookies / Authorization headers
    allow_methods=["*"],              # Allow GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],              # Allow Content-Type, Authorization, etc.
)

# ----------------------------------------------------------
# Register routers
# ----------------------------------------------------------
# auth_router handles: POST /auth/register, POST /auth/login, GET /auth/me
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])

# evaluate_router handles: POST /evaluate/
app.include_router(evaluate_router, prefix="/evaluate", tags=["Evaluation"])


# ----------------------------------------------------------
# Health-check routes (Phase 1 requirements)
# ----------------------------------------------------------

@app.get("/", tags=["Health"])
def root():
    """Root endpoint — confirms the API is online."""
    return {"message": "Resume Evaluator API is running"}


@app.get("/ping", tags=["Health"])
def ping():
    """Simple ping — used to check if the server is alive."""
    return {"status": "ok"}


@app.get("/hello/{name}", tags=["Health"])
def hello(name: str):
    """Greeting route — demonstrates path parameters."""
    return {"message": f"Hello, {name}!"}
