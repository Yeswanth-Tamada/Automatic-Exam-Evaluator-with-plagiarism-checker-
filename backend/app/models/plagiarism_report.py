import uuid
from datetime import datetime, timezone
from sqlalchemy import Float, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base

class PlagiarismReport(Base):
	__tablename__ = "plagiarism_reports"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False)
	submission_a_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("submissions.id"), nullable=False)
	submission_b_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("submissions.id"), nullable=False)
	semantic_similarity: Mapped[float] = mapped_column(Float, nullable=False)
	lexical_overlap: Mapped[float] = mapped_column(Float, nullable=False)
	rare_phrase_overlap: Mapped[float] = mapped_column(Float, nullable=False)
	shared_error_score: Mapped[float] = mapped_column(Float, nullable=False)
	risk_score: Mapped[float] = mapped_column(Float, nullable=False)
	risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
