import json
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from app.models.exam import Exam
from app.models.question import Question
from app.models.student import Student
from app.schemas.exam import ExamCreate, StudentCreate

async def create_exam(db: AsyncSession, exam_data: ExamCreate, teacher_id: UUID) -> Exam:
	exam = Exam(
		title=exam_data.title,
		subject=exam_data.subject,
		total_marks=exam_data.total_marks,
		teacher_id=teacher_id,
		status="active"
	)
	db.add(exam)
	await db.flush()  # get exam.id
	for q in exam_data.questions:
		question = Question(
			exam_id=exam.id,
			question_number=q.question_number,
			question_text=q.question_text,
			model_answer=q.model_answer,
			key_points=json.dumps(q.key_points),
			max_marks=q.max_marks
		)
		db.add(question)
	await db.commit()
	await db.refresh(exam)
	# Load questions
	await db.refresh(exam, attribute_names=["questions"])
	return exam

async def get_exam_by_id(db: AsyncSession, exam_id: UUID) -> Optional[Exam]:
	result = await db.execute(
		select(Exam).options(joinedload(Exam.questions)).where(Exam.id == exam_id)
	)
	return result.scalars().unique().first()

async def get_all_exams_for_teacher(db: AsyncSession, teacher_id: UUID) -> List[Exam]:
	result = await db.execute(
		select(Exam).options(joinedload(Exam.questions)).where(Exam.teacher_id == teacher_id)
	)
	return result.scalars().unique().all()

async def get_all_exams(db: AsyncSession) -> List[Exam]:
	result = await db.execute(
		select(Exam).options(joinedload(Exam.questions))
	)
	return result.scalars().unique().all()

async def add_student_to_exam(db: AsyncSession, exam_id: UUID, student_data: StudentCreate) -> Student:
	student = Student(
		roll_number=student_data.roll_number,
		full_name=student_data.full_name,
		exam_id=exam_id
	)
	db.add(student)
	await db.commit()
	await db.refresh(student)
	return student

async def get_students_for_exam(db: AsyncSession, exam_id: UUID) -> List[Student]:
	result = await db.execute(
		select(Student).where(Student.exam_id == exam_id)
	)
	return result.scalars().all()

async def delete_exam(db: AsyncSession, exam_id: UUID) -> bool:
	result = await db.execute(select(Exam).where(Exam.id == exam_id))
	exam = result.scalars().first()
	if not exam:
		return False
	await db.delete(exam)
	await db.commit()
	return True
