"""
tests/test_backend.py — Backend test suite (auth, PDF, evaluate endpoint, LLM)
Run from project root:  python -W ignore tests/test_backend.py
"""
import sys, io, warnings, os, importlib
warnings.filterwarnings("ignore")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
results = []

def check(label, cond, detail=""):
    s = "PASS" if cond else "FAIL"
    results.append((s, label))
    if not cond:
        print(f"[{s}]  {label}  <<  {detail}")
    else:
        print(f"[{s}]  {label}")


# ─────────────────────────────────────────────────────────────
print("=" * 55)
print("AUTH — Register + Login + JWT")
print("=" * 55)

r = client.post("/auth/register", json={"name": "Eval Tester", "email": "eval@test.com", "password": "EvalPass123"})
check("Register user -> 201 or 400 (already exists)", r.status_code in (201, 400))

r = client.post("/auth/login", json={"email": "eval@test.com", "password": "EvalPass123"})
check("Login -> 200", r.status_code == 200)
check("Login returns access_token", "access_token" in r.json())
TOKEN = r.json().get("access_token", "")
H = {"Authorization": f"Bearer {TOKEN}"}

r = client.get("/auth/me", headers=H)
check("/auth/me with valid token -> 200", r.status_code == 200)
check("/auth/me no token -> 401", client.get("/auth/me").status_code == 401)


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("PDF UTILS — extract_pdf_text()")
print("=" * 55)

from app.services.pdf_utils import extract_pdf_text

# 1. Empty bytes
try:
    extract_pdf_text(b"")
    check("Empty bytes -> ValueError", False, "no exception")
except ValueError as e:
    check("Empty bytes -> ValueError", True)

# 2. Non-PDF garbage
try:
    extract_pdf_text(b"Not a PDF at all")
    check("Non-PDF bytes -> ValueError", False, "no exception")
except ValueError as e:
    check("Non-PDF bytes -> ValueError", True)

# 3. Corrupted PDF header
try:
    extract_pdf_text(b"%PDF-1.4 corrupted " + b"\x00" * 200)
    check("Corrupted PDF -> ValueError", False, "no exception")
except ValueError as e:
    check("Corrupted PDF -> ValueError", True)

# 4. Valid PDF with text (using pypdf writer)
import pypdf
from pypdf.generic import DecodedStreamObject

writer = pypdf.PdfWriter()
page = writer.add_blank_page(width=612, height=792)
pdf_buf = io.BytesIO()
writer.write(pdf_buf)
pdf_bytes = pdf_buf.getvalue()
try:
    text = extract_pdf_text(pdf_bytes)
    check("Blank page PDF extracts text or raises ValueError", True)
except ValueError as e:
    check("Blank page PDF raises ValueError (no text)", "text" in str(e).lower() or "extract" in str(e).lower(), str(e)[:60])


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("EVALUATE ENDPOINT — /evaluate/ (backend)")
print("=" * 55)

# 1. No auth -> 401
r = client.post("/evaluate/", data={"job_description": "Looking for a software developer with Python experience", "prompt": ""},
                files={"resume": ("cv.pdf", io.BytesIO(b"%PDF-1.4 fake"), "application/pdf")})
check("No token -> 401", r.status_code == 401)

# 2. Non-PDF -> 400
r = client.post("/evaluate/", data={"job_description": "Looking for a software developer with Python experience", "prompt": ""},
                files={"resume": ("cv.txt", io.BytesIO(b"plain text"), "text/plain")}, headers=H)
check("Non-PDF file -> 400", r.status_code == 400, r.json().get("detail", "")[:60])

# 3. Empty file -> 400
r = client.post("/evaluate/", data={"job_description": "Looking for a software developer with Python experience", "prompt": ""},
                files={"resume": ("cv.pdf", io.BytesIO(b""), "application/pdf")}, headers=H)
check("Empty PDF -> 400", r.status_code == 400, r.json().get("detail", "")[:60])

# 4. Corrupted PDF -> 422
r = client.post("/evaluate/", data={"job_description": "Looking for a software developer with Python experience", "prompt": ""},
                files={"resume": ("cv.pdf", io.BytesIO(b"%PDF-1.4 broken"), "application/pdf")}, headers=H)
check("Corrupted PDF -> 422", r.status_code == 422, r.json().get("detail", "")[:60])

# 5. Missing job_description -> 422
r = client.post("/evaluate/", data={"prompt": ""},
                files={"resume": ("cv.pdf", io.BytesIO(b"%PDF fake"), "application/pdf")}, headers=H)
check("Missing job_description -> 422", r.status_code == 422)

# 6. Bad JWT -> 401
r = client.post("/evaluate/", data={"job_description": "Looking for a software developer with Python experience", "prompt": ""},
                files={"resume": ("cv.pdf", io.BytesIO(b"%PDF fake"), "application/pdf")},
                headers={"Authorization": "Bearer bad.token.value"})
check("Invalid JWT -> 401", r.status_code == 401)


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("LLM MODULE — error handling without real API key")
print("=" * 55)

from app.services import llm as llm_mod
from app.services.llm import evaluate_resume as llm_eval

saved_key = llm_mod.OPENAI_API_KEY
llm_mod.OPENAI_API_KEY = ""

try:
    llm_eval("Software Engineer", "5 years Python", "")
    check("Empty API key -> ValueError", False, "no exception raised")
except ValueError as e:
    check("Empty API key -> ValueError", True, str(e)[:60])
except Exception as e:
    check("Empty API key -> ValueError", False, f"{type(e).__name__}: {e}")
finally:
    llm_mod.OPENAI_API_KEY = saved_key


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("FRONTEND FILES & CONTENT")
print("=" * 55)

frontend_checks = [
    "frontend/src/pages/EvaluatorPage.jsx",
    "frontend/src/services/evaluator.js",
    "frontend/src/App.jsx",
]
for f in frontend_checks:
    check(f"Exists: {f}", os.path.exists(f))

app_jsx = open("frontend/src/App.jsx").read()
check("App.jsx: /evaluate route", "/evaluate" in app_jsx)
check("App.jsx: EvaluatorPage import", "EvaluatorPage" in app_jsx)
check("App.jsx: nav link Evaluate Resume", "Evaluate Resume" in app_jsx)
check("App.jsx: ProtectedRoute for /evaluate", "ProtectedRoute" in app_jsx)

eval_js = open("frontend/src/services/evaluator.js").read()
check("evaluator.js: uses FormData", "FormData" in eval_js)
check("evaluator.js: posts to /evaluate/", "/evaluate/" in eval_js)
check("evaluator.js: appends resume", '"resume"' in eval_js or "'resume'" in eval_js)
check("evaluator.js: appends job_description", "job_description" in eval_js)
check("evaluator.js: no manual headers override", "headers:" not in eval_js and "headers =" not in eval_js)

eval_page = open("frontend/src/pages/EvaluatorPage.jsx").read()
check("EvaluatorPage: file input", 'type="file"' in eval_page)
check("EvaluatorPage: pdf accept attr", "pdf" in eval_page.lower())
check("EvaluatorPage: jobDescription state", "jobDescription" in eval_page)
check("EvaluatorPage: prompt state", "prompt" in eval_page)
check("EvaluatorPage: loading state", "LOADING" in eval_page)
check("EvaluatorPage: error state", "ERROR" in eval_page)
check("EvaluatorPage: success/result display", "SUCCESS" in eval_page and "result" in eval_page)
check("EvaluatorPage: FormData NOT used directly (service handles it)", "FormData" not in eval_page)


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("BACKEND FILES")
print("=" * 55)

backend_files = [
    "backend/app/services/llm.py",
    "backend/app/services/pdf_utils.py",
    "backend/app/routers/evaluate.py",
    "backend/app/schemas.py",
    "backend/app/main.py",
    "backend/requirements.txt",
    "backend/.env.example",
]
for f in backend_files:
    check(f"Exists: {f}", os.path.exists(f))

schemas = open("backend/app/schemas.py").read()
check("schemas.py: EvaluateResponse defined", "EvaluateResponse" in schemas)

main_py = open("backend/app/main.py").read()
check("main.py: evaluate router included", "evaluate" in main_py)
check("main.py: sys.path.insert removed (clean imports)", "sys.path.insert" not in main_py)

reqs = open("backend/requirements.txt").read()
check("requirements.txt: openai listed", "openai" in reqs)
check("requirements.txt: pypdf listed", "pypdf" in reqs)


# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("SUMMARY")
print("=" * 55)
passed = sum(1 for s, _ in results if s == "PASS")
failed = sum(1 for s, _ in results if s == "FAIL")
print(f"PASSED: {passed}  /  FAILED: {failed}  /  TOTAL: {len(results)}")
if failed:
    print()
    print("FAILED TESTS:")
    for s, label in results:
        if s == "FAIL":
            print(f"  [FAIL] {label}")
