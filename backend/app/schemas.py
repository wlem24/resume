# ============================================================
# backend/app/schemas.py — Pydantic Request & Response Models
# ============================================================
# These models serve two purposes:
#   1. VALIDATE incoming request data (FastAPI validates before the handler runs)
#   2. SERIALIZE outgoing response data (controls exactly what the client sees)
#
# FIX applied: All response schemas now use Pydantic v2 syntax:
#   model_config = ConfigDict(from_attributes=True)
# The old `class Config: orm_mode = True` was deprecated in Pydantic v2.
# "from_attributes=True" allows Pydantic to read values from SQLAlchemy
# ORM objects (which use attribute access) instead of dict-style access.
# ============================================================

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ----------------------------------------------------------
# User / Auth Schemas
# ----------------------------------------------------------

class UserCreate(BaseModel):
    """Request body for POST /auth/register."""
    name: str = Field(..., min_length=1, description="Full name of the new user")
    email: EmailStr = Field(..., description="Must be a valid email address")
    password: str = Field(..., min_length=8, description="Minimum 8 characters")


class UserResponse(BaseModel):
    """Shape of user data returned to the client. Never includes the password."""
    id: int
    name: str
    email: EmailStr
    role: str

    # from_attributes=True allows Pydantic to read SQLAlchemy ORM objects
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    """Request body for POST /auth/login."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Returned after a successful login."""
    access_token: str
    token_type: str = "bearer"


# ----------------------------------------------------------
# Upload Schemas
# ----------------------------------------------------------

class UploadResponse(BaseModel):
    """Describes a single uploaded file returned to the client."""
    id: int
    filename: str           # safe name as stored on disk
    original_filename: str  # original name from the user's computer
    content_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------
# Comment Schemas
# ----------------------------------------------------------

class CommentCreate(BaseModel):
    """Request body for POST /comments/."""
    text: str = Field(..., min_length=1)


class CommentResponse(BaseModel):
    """Describes a single comment returned to the client."""
    id: int
    text: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------
# Job Description Schemas
# ----------------------------------------------------------

class JobDescriptionCreate(BaseModel):
    """Request body for POST /jobs/."""
    title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)


class JobDescriptionResponse(BaseModel):
    """Describes a single job description returned to the client."""
    id: int
    title: str
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------
# Evaluation Schemas
# ----------------------------------------------------------

class EvaluateResponse(BaseModel):
    """
    Returned by POST /evaluate/ after the AI processes the resume.
    `result` contains the full six-section evaluation text from OpenAI.
    """
    result: str
