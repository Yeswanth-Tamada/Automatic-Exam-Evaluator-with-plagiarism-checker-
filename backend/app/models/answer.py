import uuid
from sqlalchemy import Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Answer(Base):
	__tablename__ = "answers"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	submission_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("submissions.id"), nullable=False)
	question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False)
	extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)

	submission = relationship("Submission", back_populates="answers")
	question = relationship("Question")
	evaluation_result = relationship("EvaluationResult", back_populates="answer", uselist=False)
