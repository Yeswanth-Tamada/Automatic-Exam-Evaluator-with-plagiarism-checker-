from typing import List, Optional
from uuid import UUID
import json
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from app.models.submission import Submission
from app.models.student import Student
from app.models.exam import Exam
from app.models.evaluation_result import EvaluationResult
from app.models.plagiarism_report import PlagiarismReport
from app.models.answer import Answer
from app.models.question import Question
from app.schemas.results import StudentResultOut, EvaluationResultOut, PlagiarismReportOut, ExamResultsSummary, QuestionOut

async def get_student_result(db, submission_id: UUID) -> StudentResultOut:
	result = await db.execute(
		select(Submission)
		.options(
			joinedload(Submission.student),
			joinedload(Submission.answers).joinedload(Answer.evaluation_result),
			joinedload(Submission.answers).joinedload(Answer.question),
		)
		.where(Submission.id == submission_id)
	)
	submission = result.scalars().unique().first()
	if not submission:
		return None
	student = submission.student
	evaluation_results = []
	total_marks_awarded = 0.0
	total_max_marks = 0
	for answer in submission.answers:
		er = answer.evaluation_result
		if er:
			er_dict = {
				"id": er.id,
				"question_id": er.question_id,
				"question_number": answer.question.question_number if answer.question else 0,
				"marks_awarded": er.marks_awarded,
				"max_marks": er.max_marks,
				"matched_points": er.matched_points,
				"missing_points": er.missing_points,
				"reason": er.reason,
			}
			evaluation_results.append(EvaluationResultOut.model_validate(er_dict))
			total_marks_awarded += er.marks_awarded
			total_max_marks += er.max_marks
	percentage = (total_marks_awarded / total_max_marks * 100) if total_max_marks else 0.0
	return StudentResultOut(
		student_id=student.id,
		roll_number=student.roll_number,
		full_name=student.full_name,
		total_marks_awarded=total_marks_awarded,
		total_max_marks=total_max_marks,
		percentage=percentage,
		evaluation_results=evaluation_results,
	)

async def get_exam_results(db, exam_id: UUID) -> Optional[ExamResultsSummary]:
	exam_result = await db.execute(select(Exam).where(Exam.id == exam_id))
	exam = exam_result.scalars().first()
	if not exam:
		return None
	questions_result = await db.execute(
		select(Question).where(Question.exam_id == exam_id).order_by(Question.question_number.asc())
	)
	questions = questions_result.scalars().all()
	question_out = [QuestionOut(question_number=q.question_number, max_marks=q.max_marks) for q in questions]
	submissions_result = await db.execute(
		select(Submission)
		.options(joinedload(Submission.student), joinedload(Submission.answers).joinedload(Answer.evaluation_result))
		.where(Submission.exam_id == exam_id)
	)
	submissions = submissions_result.scalars().unique().all()
	student_results = []
	completed_students = 0
	total_percentage = 0.0
	for submission in submissions:
		if submission.status in ("completed", "evaluated"):
			sr = await get_student_result(db, submission.id)
			if sr:
				student_results.append(sr)
				completed_students += 1
				total_percentage += sr.percentage
	result_count = len(student_results)
	average_percentage = (total_percentage / result_count) if result_count else 0.0
	plagiarism_reports = await get_plagiarism_reports_for_exam(db, exam_id)
	return ExamResultsSummary(
		exam_id=exam.id,
		exam_title=exam.title,
		total_students=len(submissions),
		completed_students=completed_students,
		average_percentage=average_percentage,
		questions=question_out,
		student_results=student_results,
		plagiarism_reports=plagiarism_reports,
	)

async def get_plagiarism_reports_for_exam(db, exam_id: UUID) -> List[PlagiarismReportOut]:
	questions_result = await db.execute(select(Question).where(Question.exam_id == exam_id))
	questions_by_id = {q.id: q for q in questions_result.scalars().all()}
	question_ids = list(questions_by_id.keys())
	if not question_ids:
		return []
	reports_result = await db.execute(
		select(PlagiarismReport)
		.where(PlagiarismReport.question_id.in_(question_ids))
	)
	reports = reports_result.scalars().all()
	# Map submission_id to student name
	submission_ids = set()
	for r in reports:
		submission_ids.add(r.submission_a_id)
		submission_ids.add(r.submission_b_id)
	students_result = await db.execute(
		select(Submission.id, Student.full_name)
		.join(Student, Submission.student_id == Student.id)
		.where(Submission.id.in_(submission_ids))
	)
	id_to_name = dict(students_result.all())
	out = []
	for r in reports:
		q = questions_by_id.get(r.question_id)
		out.append(PlagiarismReportOut(
			id=r.id,
			question_id=r.question_id,
			question_number=q.question_number if q else 0,
			submission_a_id=r.submission_a_id,
			submission_b_id=r.submission_b_id,
			student_a_name=id_to_name.get(r.submission_a_id, ""),
			student_b_name=id_to_name.get(r.submission_b_id, ""),
			risk_score=r.risk_score,
			risk_level=r.risk_level,
			semantic_similarity=r.semantic_similarity,
			lexical_overlap=r.lexical_overlap,
		))
	return out
