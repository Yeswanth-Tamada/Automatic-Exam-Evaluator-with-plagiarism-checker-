import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Student(Base):
	__tablename__ = "students"

	id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	roll_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
	full_name: Mapped[str] = mapped_column(String(255), nullable=False)
	exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id"), nullable=False)

	exam = relationship("Exam")
	submissions = relationship("Submission", back_populates="student", cascade="all, delete-orphan")
