from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models.exam import Exam
from app.models.student import Student
from app.models.submission import Submission
from app.schemas.auth import UserOut
from app.schemas.submission import SubmissionOut
from app.services import auth_service, file_service
from app.workers.ocr_worker import process_ocr


router = APIRouter(prefix="/exams", tags=["submissions"])

ALLOWED_CONTENT_TYPES = {"application/pdf", "image/jpeg", "image/png", "image/jpg"}


@router.post("/{exam_id}/submissions/{student_id}/upload", response_model=SubmissionOut)
async def upload_submission(
	exam_id: UUID,
	student_id: UUID,
	file: UploadFile = File(...),
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin")),
):
	if file.content_type not in ALLOWED_CONTENT_TYPES:
		raise HTTPException(status_code=400, detail="Only PDF, JPEG, or PNG files are allowed")

	exam_result = await db.execute(select(Exam).where(Exam.id == exam_id))
	exam = exam_result.scalars().first()
	if exam is None:
		raise HTTPException(status_code=404, detail="Exam not found")

	student_result = await db.execute(
		select(Student).where(Student.id == student_id, Student.exam_id == exam_id)
	)
	student = student_result.scalars().first()
	if student is None:
		raise HTTPException(status_code=404, detail="Student not found for this exam")

	file_path = file_service.save_upload(file, str(exam_id), str(student_id))

	submission = Submission(
		exam_id=exam_id,
		student_id=student_id,
		file_path=file_path,
		status="pending",
	)
	db.add(submission)
	await db.commit()
	await db.refresh(submission)

	process_ocr.delay(str(submission.id), file_path)

	return submission


@router.get("/{exam_id}/submissions", response_model=list[SubmissionOut])
async def list_submissions(
	exam_id: UUID,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin")),
):
	result = await db.execute(
		select(Submission).where(Submission.exam_id == exam_id).order_by(Submission.uploaded_at.desc())
	)
	return result.scalars().all()


@router.get("/{exam_id}/submissions/{submission_id}", response_model=SubmissionOut)
async def get_submission(
	exam_id: UUID,
	submission_id: UUID,
	db: AsyncSession = Depends(get_db),
	current_user: UserOut = Depends(auth_service.require_role("teacher", "admin")),
):
	result = await db.execute(
		select(Submission).where(Submission.id == submission_id, Submission.exam_id == exam_id)
	)
	submission = result.scalars().first()
	if submission is None:
		raise HTTPException(status_code=404, detail="Submission not found")
	return submission
