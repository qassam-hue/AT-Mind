import uuid
from datetime import datetime

from sqlalchemy import (
    String, Text, Integer, Float, ForeignKey, DateTime, JSON, Boolean, LargeBinary,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    university: Mapped[str | None] = mapped_column(String, nullable=True)
    role: Mapped[str] = mapped_column(String, default="student")  # student | admin
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    submissions: Mapped[list["Submission"]] = relationship(back_populates="user")


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    code: Mapped[str | None] = mapped_column(String, nullable=True)
    title: Mapped[str] = mapped_column(String)
    university: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    tas: Mapped[list["TA"]] = relationship(back_populates="course")


class TA(Base):
    __tablename__ = "tas"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    course_id: Mapped[str] = mapped_column(String, ForeignKey("courses.id"))
    name: Mapped[str] = mapped_column(String)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    course: Mapped[Course] = relationship(back_populates="tas")
    personas: Mapped[list["TAPersona"]] = relationship(back_populates="ta")


class TAPersona(Base):
    __tablename__ = "ta_personas"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    ta_id: Mapped[str] = mapped_column(String, ForeignKey("tas.id"))
    version: Mapped[int] = mapped_column(Integer, default=1)
    persona_json: Mapped[dict] = mapped_column(JSON)
    created_by: Mapped[str | None] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    ta: Mapped[TA] = relationship(back_populates="personas")


class Submission(Base):
    __tablename__ = "submissions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    course_id: Mapped[str | None] = mapped_column(String, ForeignKey("courses.id"), nullable=True)
    ta_id: Mapped[str | None] = mapped_column(String, ForeignKey("tas.id"), nullable=True)
    status: Mapped[str] = mapped_column(String, default="queued")  # queued|processing|completed|failed
    manual_hash: Mapped[str | None] = mapped_column(String, nullable=True)
    parent_submission_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="submissions")
    files: Mapped[list["SubmissionFile"]] = relationship(back_populates="submission", cascade="all, delete-orphan")
    evaluations: Mapped[list["Evaluation"]] = relationship(back_populates="submission", cascade="all, delete-orphan")


class SubmissionFile(Base):
    __tablename__ = "submission_files"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    submission_id: Mapped[str] = mapped_column(String, ForeignKey("submissions.id"))
    kind: Mapped[str] = mapped_column(String)  # report | manual | source
    filename: Mapped[str] = mapped_column(String)
    mime: Mapped[str | None] = mapped_column(String, nullable=True)
    size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    storage_path: Mapped[str] = mapped_column(String)
    sha256: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    submission: Mapped[Submission] = relationship(back_populates="files")


class Evaluation(Base):
    __tablename__ = "evaluations"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    submission_id: Mapped[str] = mapped_column(String, ForeignKey("submissions.id"))
    status: Mapped[str] = mapped_column(String, default="queued")
    predicted_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence: Mapped[str | None] = mapped_column(String, nullable=True)
    model: Mapped[str | None] = mapped_column(String, nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String, nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    token_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    result_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    raw_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    submission: Mapped[Submission] = relationship(back_populates="evaluations")
    items: Mapped[list["EvaluationItem"]] = relationship(back_populates="evaluation", cascade="all, delete-orphan")


class EvaluationItem(Base):
    __tablename__ = "evaluation_items"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    evaluation_id: Mapped[str] = mapped_column(String, ForeignKey("evaluations.id"))
    item_id: Mapped[str] = mapped_column(String)
    title: Mapped[str] = mapped_column(String)
    page_refs: Mapped[list | None] = mapped_column(JSON, nullable=True)
    max_score: Mapped[float] = mapped_column(Float)
    awarded: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String)  # complete|partial|missing|unverified
    severity: Mapped[str] = mapped_column(String)  # minor|major|critical
    evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    why_lost: Mapped[str | None] = mapped_column(Text, nullable=True)
    ta_rule: Mapped[str | None] = mapped_column(Text, nullable=True)
    fix_steps: Mapped[list | None] = mapped_column(JSON, nullable=True)

    evaluation: Mapped[Evaluation] = relationship(back_populates="items")


class PromptVersion(Base):
    __tablename__ = "prompt_versions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    version: Mapped[str] = mapped_column(String, unique=True)
    prompt_text_hash: Mapped[str | None] = mapped_column(String, nullable=True)
    model: Mapped[str | None] = mapped_column(String, nullable=True)
    changelog: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)
    action: Mapped[str] = mapped_column(String)
    entity: Mapped[str | None] = mapped_column(String, nullable=True)
    entity_id: Mapped[str | None] = mapped_column(String, nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
