from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services import result_service
from app.schemas.results import ExamResultsSummary, StudentResultOut, PlagiarismReportOut
from app.services.auth_service import require_role
import csv
import io

router = APIRouter(prefix="/results", tags=["results"])

@router.get("/exam/{exam_id}", response_model=ExamResultsSummary)
async def get_exam_results(exam_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(require_role("teacher", "admin"))):
	summary = await result_service.get_exam_results(db, exam_id)
	if not summary:
		raise HTTPException(status_code=404, detail="Exam not found")
	return summary

@router.get("/submission/{submission_id}", response_model=StudentResultOut)
async def get_submission_result(submission_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(require_role("teacher", "admin"))):
	result = await result_service.get_student_result(db, submission_id)
	if not result:
		raise HTTPException(status_code=404, detail="Submission not found")
	return result

@router.get("/exam/{exam_id}/plagiarism", response_model=list[PlagiarismReportOut])
async def get_exam_plagiarism(exam_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(require_role("teacher", "admin"))):
	reports = await result_service.get_plagiarism_reports_for_exam(db, exam_id)
	return sorted(reports, key=lambda r: r.risk_score, reverse=True)

@router.get("/exam/{exam_id}/export")
async def export_exam_results(exam_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(require_role("teacher", "admin"))):
	summary = await result_service.get_exam_results(db, exam_id)
	if not summary:
		raise HTTPException(status_code=404, detail="Exam not found")
	output = io.StringIO()
	writer = csv.writer(output)
	# Header
	q_count = 0
	if summary.student_results:
		q_count = len(summary.student_results[0].evaluation_results)
	header = ["Roll Number", "Student Name"] + [f"Q{i+1} Marks" for i in range(q_count)] + ["Total Marks", "Percentage"]
	writer.writerow(header)
	for sr in summary.student_results:
		row = [sr.roll_number, sr.full_name]
		row += [er.marks_awarded for er in sr.evaluation_results]
		row += [sr.total_marks_awarded, sr.percentage]
		writer.writerow(row)
	output.seek(0)
	return StreamingResponse(output, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=exam_{exam_id}_results.csv"})
