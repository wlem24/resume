# ============================================================
# routers/evaluate.py — Resume Evaluation Endpoint
# ============================================================
# This router handles the core feature of the app:
# submitting a resume + job description for AI evaluation.
#
# Current state: PLACEHOLDER response (Phase 5).
# Future: Replace the placeholder with a real AI call (e.g. Claude API).
#
# The endpoint is PROTECTED — a valid JWT token is required.
# Unauthenticated requests receive HTTP 401 Unauthorized.
# ============================================================

from fastapi import APIRouter, Depends, File, Form, UploadFile

# Import the dependency that validates the JWT token
from auth_utils import get_current_user
from schemas import EvaluateResponse

router = APIRouter()


@router.post(
    "/",
    response_model=EvaluateResponse,
    summary="Evaluate a resume against a job description",
)
def evaluate(
    # --- Form fields ---
    # These arrive as multipart/form-data because the request also
    # includes a file upload. JSON bodies cannot contain file uploads.
    job_description: str = Form(
        ...,                                    # required
        description="The job description text to evaluate the resume against",
    ),
    prompt: str = Form(
        "",                                     # optional, defaults to empty string
        description="Optional custom instructions for the AI evaluator",
    ),
    # --- File upload ---
    resume: UploadFile = File(
        ...,                                    # required
        description="The resume file (PDF, DOC, DOCX)",
    ),
    # --- Protected route dependency ---
    # FastAPI calls get_current_user() before running this function.
    # If the JWT is missing or invalid, a 401 is returned automatically.
    # If valid, `current_user` is the dict from our in-memory store.
    current_user: dict = Depends(get_current_user),
):
    """
    Submit a resume for evaluation against a job description.

    **Requires authentication** — include the JWT in the header:
    ```
    Authorization: Bearer <your_token>
    ```

    **Request body** (multipart/form-data):
    - `job_description` (string, required)
    - `prompt` (string, optional)
    - `resume` (file, required — PDF/DOC/DOCX)

    **Returns** a placeholder evaluation result.
    Replace the placeholder logic here with a real AI call in Phase 7.
    """
    # ----------------------------------------------------------------
    # PLACEHOLDER RESPONSE
    # ----------------------------------------------------------------
    # This block confirms that all three inputs arrived correctly.
    # When you integrate an AI model, replace this entire block with
    # the real evaluation logic.
    # ----------------------------------------------------------------
    placeholder_result = (
        f"Evaluation request received successfully!\n\n"
        f"Authenticated user: {current_user['email']}\n"
        f"Resume file: {resume.filename} ({resume.content_type})\n"
        f"Job description preview: {job_description[:120].strip()}...\n"
        f"Custom prompt: {prompt if prompt else '(none provided)'}\n\n"
        f"[PLACEHOLDER] This is a placeholder response.\n"
        f"Replace this block with a real AI evaluation in the next phase."
    )

    return EvaluateResponse(result=placeholder_result)
