# ============================================================
# schemas.py — Pydantic Request & Response Models
# ============================================================
# Pydantic models do two things:
#   1. VALIDATE incoming request data (types, length, format)
#   2. SHAPE outgoing response data (what the client sees)
#
# FastAPI reads these models and also auto-generates the
# Swagger UI documentation from them.
# ============================================================

from pydantic import BaseModel, EmailStr, Field


# ----------------------------------------------------------
# Authentication Schemas
# ----------------------------------------------------------

class RegisterRequest(BaseModel):
    """
    Data the client sends when creating a new account.
    All three fields are required.
    """
    name: str = Field(
        ...,                          # ... means required (no default)
        min_length=1,
        description="Full name of the user",
        examples=["Alice Smith"],
    )
    email: EmailStr = Field(
        ...,
        description="Must be a valid email address",
        examples=["alice@example.com"],
    )
    password: str = Field(
        ...,
        min_length=8,                 # Enforced by Pydantic before the handler runs
        description="Password — minimum 8 characters",
        examples=["securePass123"],
    )


class LoginRequest(BaseModel):
    """
    Data the client sends when logging in.
    """
    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(..., examples=["securePass123"])


class UserResponse(BaseModel):
    """
    What the API returns when describing a user.
    Note: hashed_password is intentionally NOT included here.
    """
    name: str | None = Field(None, description="User's full name (may be None for legacy accounts)")
    email: EmailStr
    role: str = Field(..., description="User role, e.g. 'user' or 'admin'")


class TokenResponse(BaseModel):
    """
    Returned after a successful login.
    The client must send access_token in the Authorization header
    as:  Authorization: Bearer <access_token>
    """
    access_token: str
    token_type: str = "bearer"       # Always "bearer" for JWT


# ----------------------------------------------------------
# Evaluation Schemas
# ----------------------------------------------------------

class EvaluateRequest(BaseModel):
    """
    JSON body version of the evaluate request.
    The /evaluate endpoint uses Form() fields instead, but this
    schema is kept here for documentation and potential future use.
    """
    job_description: str = Field(
        ...,
        min_length=1,
        description="The job description to evaluate the resume against",
    )
    prompt: str = Field(
        "",
        description="Optional custom instructions for the AI evaluator",
    )


class EvaluateResponse(BaseModel):
    """
    What the /evaluate endpoint returns.
    Currently a placeholder string; will contain AI output in the future.
    """
    result: str = Field(..., description="The evaluation result text")
