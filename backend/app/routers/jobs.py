from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth_utils import get_current_user
from ..database import get_db

router = APIRouter()


@router.post("/", response_model=schemas.JobDescriptionResponse)
def create_job(request: schemas.JobDescriptionCreate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    job = crud.create_job_description(
        db,
        owner_id=current_user.id,
        title=request.title,
        description=request.description,
    )
    return job


@router.get("/", response_model=list[schemas.JobDescriptionResponse])
def list_jobs(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_jobs_for_user(db, current_user.id)
