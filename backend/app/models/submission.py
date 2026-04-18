import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Submission(Base):
	__tablename__ = "submissions"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id"), nullable=False)
	student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
	file_path: Mapped[str] = mapped_column(String(500), nullable=False)
	ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
	status: Mapped[str] = mapped_column(String(50), default="pending")
	uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
	processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

	exam = relationship("Exam", back_populates="submissions")
	student = relationship("Student", back_populates="submissions")
	answers = relationship("Answer", back_populates="submission", cascade="all, delete-orphan")
	evaluation_results = relationship("EvaluationResult", back_populates="submission", cascade="all, delete-orphan")
