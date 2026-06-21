# ============================================================
# backend/app/services/pdf_utils.py — PDF Text Extraction
# ============================================================
# Moved from backend/pdf_utils.py → backend/app/services/pdf_utils.py
# so it lives inside the app package alongside the LLM service.
#
# Requirements: pip install pypdf
# ============================================================

import io
import pypdf


def extract_pdf_text(file_bytes: bytes) -> str:
    """
    Extract all readable text from a PDF file.

    Args:
        file_bytes: Raw bytes of the PDF (e.g. from UploadFile.read()).

    Returns:
        Clean concatenated text from all pages.

    Raises:
        ValueError: Empty file, corrupted PDF, or image-only PDF.
    """
    if not file_bytes:
        raise ValueError("The uploaded file is empty (0 bytes).")

    try:
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    except pypdf.errors.PdfReadError as exc:
        raise ValueError(f"Could not read the PDF file. It may be corrupted: {exc}")
    except Exception as exc:
        raise ValueError(f"Failed to parse the uploaded file as a PDF: {exc}")

    if len(reader.pages) == 0:
        raise ValueError("The PDF has no pages.")

    text_parts: list[str] = []
    for page in reader.pages:
        try:
            page_text = page.extract_text()
            if page_text and page_text.strip():
                text_parts.append(page_text.strip())
        except Exception:
            continue  # skip unreadable pages, continue with the rest

    full_text = "\n\n".join(text_parts).strip()

    if not full_text:
        raise ValueError(
            "No text could be extracted from the PDF. "
            "This usually means the PDF contains only scanned images. "
            "Please upload a text-based PDF or one with selectable text."
        )

    return full_text
