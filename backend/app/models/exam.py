import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Exam(Base):
	__tablename__ = "exams"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	title: Mapped[str] = mapped_column(String(255), nullable=False)
	subject: Mapped[str] = mapped_column(String(255), nullable=False)
	teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
	total_marks: Mapped[int] = mapped_column(Integer, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
	status: Mapped[str] = mapped_column(String(50), default="active")

	teacher = relationship("User", back_populates="exams")
	questions = relationship("Question", back_populates="exam", cascade="all, delete-orphan")
	submissions = relationship("Submission", back_populates="exam", cascade="all, delete-orphan")
