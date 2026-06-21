from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..auth_utils import get_current_user
from ..database import get_db

router = APIRouter()


@router.post("/", response_model=schemas.CommentResponse)
def post_comment(request: schemas.CommentCreate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    comment = crud.create_comment(db, owner_id=current_user.id, text=request.text)
    return comment


@router.get("/", response_model=list[schemas.CommentResponse])
def list_comments(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_comments_for_user(db, current_user.id)
