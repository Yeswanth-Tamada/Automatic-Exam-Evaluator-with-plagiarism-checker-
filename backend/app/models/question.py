import uuid
from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Question(Base):
	__tablename__ = "questions"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id"), nullable=False)
	question_number: Mapped[int] = mapped_column(Integer, nullable=False)
	question_text: Mapped[str] = mapped_column(Text, nullable=False)
	model_answer: Mapped[str] = mapped_column(Text, nullable=False)
	key_points: Mapped[str] = mapped_column(Text, nullable=False)  # JSON string
	max_marks: Mapped[int] = mapped_column(Integer, nullable=False)

	exam = relationship("Exam", back_populates="questions")
