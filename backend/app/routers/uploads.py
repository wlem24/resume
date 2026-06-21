from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth_utils import get_current_user
from ..database import get_db

router = APIRouter()
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/", response_model=schemas.UploadResponse)
async def upload_pdf(
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are allowed")

    safe_filename = f"{current_user.id}_{int(datetime.utcnow().timestamp())}_{file.filename}"
    saved_path = UPLOAD_DIR / safe_filename

    with saved_path.open("wb") as buffer:
        content = await file.read()
        buffer.write(content)

    upload = crud.create_upload(
        db,
        owner_id=current_user.id,
        filename=safe_filename,
        original_filename=file.filename,
        content_type=file.content_type,
    )
    return upload


@router.get("/", response_model=list[schemas.UploadResponse])
def list_uploads(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_uploads_for_user(db, current_user.id)
