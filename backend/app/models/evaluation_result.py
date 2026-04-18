import uuid
from datetime import datetime, timezone
from sqlalchemy import Float, Integer, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class EvaluationResult(Base):
	__tablename__ = "evaluation_results"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	answer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("answers.id"), unique=True, nullable=False)
	question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False)
	submission_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("submissions.id"), nullable=False)
	marks_awarded: Mapped[float] = mapped_column(Float, nullable=False)
	max_marks: Mapped[int] = mapped_column(Integer, nullable=False)
	matched_points: Mapped[str] = mapped_column(Text, nullable=False)  # JSON string
	missing_points: Mapped[str] = mapped_column(Text, nullable=False)  # JSON string
	reason: Mapped[str] = mapped_column(Text, nullable=False)
	evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

	answer = relationship("Answer", back_populates="evaluation_result", uselist=False)
	submission = relationship("Submission", back_populates="evaluation_results")
