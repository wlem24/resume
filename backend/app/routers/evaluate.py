# ============================================================
# backend/app/routers/evaluate.py — Resume Evaluation Endpoint
# ============================================================
# POST /evaluate/
#
# Full flow:
#   1. Validate JWT token (get_current_user dependency)
#   2. Accept multipart/form-data with:
#        - job_description (str, required)
#        - prompt          (str, optional)
#        - resume          (PDF UploadFile, required)
#   3. Validate the uploaded file is a PDF
#   4. Read and extract text from the PDF (services/pdf_utils.py)
#   5. Send job description + resume text to OpenAI (services/llm.py)
#   6. Return the AI evaluation result
#
# REQUIRES:
#   - OPENAI_API_KEY in backend/.env
#   - pip install openai pypdf
# ============================================================

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..auth_utils import get_current_user
from ..database import get_db
from ..schemas import EvaluateResponse

# Clean relative imports — no sys.path hack required.
# llm.py and pdf_utils.py now live in app/services/ as part of the package.
from ..services.llm import evaluate_resume
from ..services.pdf_utils import extract_pdf_text

router = APIRouter()


@router.post(
    "/",
    response_model=EvaluateResponse,
    summary="Evaluate a resume against a job description using AI",
)
async def evaluate(
    # ── Form fields (multipart/form-data) ─────────────────
    job_description: str = Form(
        ...,
        description="The full job description to evaluate the resume against",
    ),
    prompt: str = Form(
        "",
        description="Optional extra instructions for the AI (e.g. 'Focus on Python skills')",
    ),
    # ── File upload ────────────────────────────────────────
    resume: UploadFile = File(
        ...,
        description="Resume in PDF format",
    ),
    # ── Auth dependency ────────────────────────────────────
    # FastAPI calls get_current_user() before this handler runs.
    # If the JWT is missing, expired, or invalid → 401 is returned automatically.
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    **Protected endpoint** — requires a valid JWT in the Authorization header.

    Accepts a PDF resume and a job description, then uses OpenAI to return a
    structured evaluation covering:
    - Match Score (0-10)
    - Key Strengths
    - Skill Gaps
    - Missing Requirements
    - Recommendation (HIRE / MAYBE / PASS)
    - Interview Readiness

    **Request** — multipart/form-data:
    ```
    job_description: string (required)
    prompt:          string (optional)
    resume:          PDF file (required)
    ```
    """
    # ── Step 1: Validate file type ─────────────────────────
    # Browsers send content-type from the file picker.  We check both the
    # MIME type AND the filename extension for defence-in-depth.
    is_pdf_mime = resume.content_type in ("application/pdf", "application/octet-stream")
    is_pdf_ext  = (resume.filename or "").lower().endswith(".pdf")

    if not (is_pdf_mime or is_pdf_ext):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Only PDF files are accepted. "
                f"Received: {resume.content_type} ({resume.filename})"
            ),
        )

    # ── Step 2: Read file bytes ────────────────────────────
    file_bytes = await resume.read()

    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded PDF file is empty (0 bytes).",
        )

    # ── Step 3: Extract PDF text ───────────────────────────
    try:
        resume_text = extract_pdf_text(file_bytes)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    # ── Step 4: Call OpenAI ────────────────────────────────
    try:
        result = evaluate_resume(
            job_description=job_description,
            resume_text=resume_text,
            prompt=prompt,
        )
    except ValueError as exc:
        # Missing or invalid API key
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )
    except RuntimeError as exc:
        # Network / timeout / API error
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )

    return EvaluateResponse(result=result)
