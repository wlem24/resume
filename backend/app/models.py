# ============================================================
# backend/app/models.py — SQLAlchemy ORM Models
# ============================================================
# Each class here maps to one database table.
# SQLAlchemy reads these class definitions and knows:
#   - What columns to create
#   - What types they are
#   - What relationships exist between tables
#
# FIX applied: Replaced `default=datetime.utcnow` with
#   `default=lambda: datetime.now(timezone.utc)`
# `datetime.utcnow()` was deprecated in Python 3.12 because it
# returns a naive datetime (no timezone info). The new form
# returns a timezone-aware datetime, which is the correct approach.
# ============================================================

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


def _now() -> datetime:
    """Return the current UTC time as a timezone-aware datetime."""
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")
    created_at = Column(DateTime(timezone=True), default=_now)

    # One user → many uploads, comments, job descriptions
    uploads = relationship("Upload", back_populates="owner", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="owner", cascade="all, delete-orphan")
    jobs = relationship("JobDescription", back_populates="owner", cascade="all, delete-orphan")


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)           # name on disk (safe)
    original_filename = Column(String, nullable=False)  # name from user's computer
    content_type = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    owner = relationship("User", back_populates="uploads")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    owner = relationship("User", back_populates="comments")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    owner = relationship("User", back_populates="jobs")
