# ============================================================
# backend/app/services/llm.py — OpenAI Resume Evaluation
# ============================================================
# Moved from backend/llm.py → backend/app/services/llm.py
# so it lives inside the app package and can be imported
# with a clean relative import instead of a sys.path hack.
#
# Setup:
#   1. Copy backend/.env.example → backend/.env
#   2. Set OPENAI_API_KEY=sk-... in backend/.env
#   3. pip install openai
# ============================================================

import os
from pathlib import Path

from dotenv import load_dotenv

# .env lives two levels up: backend/app/services/ → backend/app/ → backend/
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from openai import (
    OpenAI,
    APIError,
    APITimeoutError,
    APIConnectionError,
    AuthenticationError,
)

# ── Constants ─────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL   = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_TOKENS     = 1500
REQUEST_TIMEOUT = 60

# ── System Prompt ──────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert HR Resume Evaluator with 20+ years of experience \
in talent acquisition across the technology industry.

Analyze the provided resume against the job description and return a structured evaluation.

Your response MUST include the following sections in order:

1. Match Score (0-10)
   A numeric score representing how well the candidate fits the role.
   10 = perfect match, 0 = no relevant experience at all.

2. Key Strengths
   3-5 bullet points highlighting what the candidate does well for THIS specific role.

3. Skill Gaps
   Bullet points listing skills mentioned in the JD that are absent or weak in the resume.

4. Missing Requirements
   Specific job requirements (years of experience, certifications, technologies, etc.)
   that the candidate does not meet.

5. Recommendation
   One of: HIRE / MAYBE / PASS
   Follow with a 2-3 sentence explanation of your decision.

6. Interview Readiness
   Assess whether the candidate should be invited for an interview.
   If yes, suggest 2-3 focus areas for the interview.

Be specific, constructive, and professional. Reference actual content from the resume and JD."""


def evaluate_resume(job_description: str, resume_text: str, prompt: str = "") -> str:
    """
    Send a resume + job description to OpenAI and return an AI evaluation.

    Args:
        job_description: Full text of the job description.
        resume_text:     Text extracted from the candidate's PDF resume.
        prompt:          Optional additional instructions.

    Returns:
        A formatted string with the six-section AI evaluation.

    Raises:
        ValueError:   OPENAI_API_KEY is missing or invalid.
        RuntimeError: Network, timeout, or API error.
    """
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is not configured. "
            "Add it to backend/.env and restart the server."
        )

    user_content = (
        f"JOB DESCRIPTION:\n{job_description}\n\n"
        f"RESUME:\n{resume_text}"
    )
    if prompt and prompt.strip():
        user_content += f"\n\nADDITIONAL INSTRUCTIONS:\n{prompt.strip()}"

    client = OpenAI(api_key=OPENAI_API_KEY, timeout=REQUEST_TIMEOUT)

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_content},
            ],
            max_tokens=MAX_TOKENS,
            temperature=0.3,
        )
        return response.choices[0].message.content

    except AuthenticationError:
        raise ValueError(
            "OpenAI authentication failed. "
            "Check that your OPENAI_API_KEY is correct and has sufficient credits."
        )
    except APITimeoutError:
        raise RuntimeError(
            f"OpenAI request timed out after {REQUEST_TIMEOUT}s. "
            "The resume or job description may be too long. Please try again."
        )
    except APIConnectionError as exc:
        raise RuntimeError(
            f"Could not connect to the OpenAI API: {exc}. "
            "Check your internet connection and try again."
        )
    except APIError as exc:
        raise RuntimeError(f"OpenAI API returned an error: {exc}")
