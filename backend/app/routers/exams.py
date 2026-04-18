from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.exam import ExamCreate, ExamOut, StudentCreate, StudentOut, QuestionOut
from app.schemas.auth import UserOut
from app.services import exam_service, auth_service
from app.database import get_db
from app.models.exam import Exam
from app.models.student import Student
import json

router = APIRouter(prefix="/exams", tags=["exams"])

def parse_questions(questions):
	# Convert key_points JSON string to list for output
	return [QuestionOut(
		id=q.id,
		question_number=q.question_number,
		question_text=q.question_text,
		model_answer=q.model_answer,
		key_points=json.loads(q.key_points),
		max_marks=q.max_marks
	) for q in questions]

@router.post("/", response_model=ExamOut)
async def create_exam(
	exam_data: ExamCreate,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin"))
):
	exam = await exam_service.create_exam(db, exam_data, current_user.id)
	# Convert key_points for output
	questions = parse_questions(exam.questions)
	return ExamOut(
		id=exam.id,
		title=exam.title,
		subject=exam.subject,
		total_marks=exam.total_marks,
		status=exam.status,
		teacher_id=exam.teacher_id,
		questions=questions,
		created_at=exam.created_at
	)

@router.get("/", response_model=List[ExamOut])
async def list_exams(
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.get_current_user)
):
	if current_user.role == "admin":
		exams = await exam_service.get_all_exams(db)
	else:
		exams = await exam_service.get_all_exams_for_teacher(db, current_user.id)
	result = []
	for exam in exams:
		questions = parse_questions(exam.questions)
		result.append(ExamOut(
			id=exam.id,
			title=exam.title,
			subject=exam.subject,
			total_marks=exam.total_marks,
			status=exam.status,
			teacher_id=exam.teacher_id,
			questions=questions,
			created_at=exam.created_at
		))
	return result

@router.get("/{exam_id}", response_model=ExamOut)
async def get_exam(
	exam_id: UUID,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin"))
):
	exam = await exam_service.get_exam_by_id(db, exam_id)
	if not exam:
		raise HTTPException(status_code=404, detail="Exam not found")
	questions = parse_questions(exam.questions)
	return ExamOut(
		id=exam.id,
		title=exam.title,
		subject=exam.subject,
		total_marks=exam.total_marks,
		status=exam.status,
		teacher_id=exam.teacher_id,
		questions=questions,
		created_at=exam.created_at
	)

@router.delete("/{exam_id}")
async def delete_exam(
	exam_id: UUID,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("admin"))
):
	deleted = await exam_service.delete_exam(db, exam_id)
	if not deleted:
		raise HTTPException(status_code=404, detail="Exam not found")
	return {"message": "Exam deleted"}

@router.post("/{exam_id}/students", response_model=StudentOut)
async def add_student(
	exam_id: UUID,
	student_data: StudentCreate,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin"))
):
	student = await exam_service.add_student_to_exam(db, exam_id, student_data)
	return student

@router.get("/{exam_id}/students", response_model=List[StudentOut])
async def get_students(
	exam_id: UUID,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin"))
):
	students = await exam_service.get_students_for_exam(db, exam_id)
	return students
