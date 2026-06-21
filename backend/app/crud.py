from sqlalchemy.orm import Session
from . import models, schemas


def get_user_by_email(db: Session, email: str) -> models.User | None:
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user_data: schemas.UserCreate, hashed_password: str) -> models.User:
    user = models.User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_upload(db: Session, owner_id: int, filename: str, original_filename: str, content_type: str) -> models.Upload:
    upload = models.Upload(
        filename=filename,
        original_filename=original_filename,
        content_type=content_type,
        owner_id=owner_id,
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)
    return upload


def get_uploads_for_user(db: Session, owner_id: int) -> list[models.Upload]:
    return db.query(models.Upload).filter(models.Upload.owner_id == owner_id).order_by(models.Upload.created_at.desc()).all()


def create_comment(db: Session, owner_id: int, text: str) -> models.Comment:
    comment = models.Comment(owner_id=owner_id, text=text)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comments_for_user(db: Session, owner_id: int) -> list[models.Comment]:
    return db.query(models.Comment).filter(models.Comment.owner_id == owner_id).order_by(models.Comment.created_at.desc()).all()


def create_job_description(db: Session, owner_id: int, title: str, description: str) -> models.JobDescription:
    job = models.JobDescription(owner_id=owner_id, title=title, description=description)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_jobs_for_user(db: Session, owner_id: int) -> list[models.JobDescription]:
    return db.query(models.JobDescription).filter(models.JobDescription.owner_id == owner_id).order_by(models.JobDescription.created_at.desc()).all()
