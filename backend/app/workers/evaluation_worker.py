import json
import re

from sqlalchemy import delete, func, select
from sqlalchemy.orm import joinedload

from app.database import SyncSessionLocal
from app.models.answer import Answer
from app.models.evaluation_result import EvaluationResult
from app.models.submission import Submission
from app.utils.llm_client import LLMClient
from app.workers.celery_app import celery_app


PROMPT_TEMPLATE = """You are a strict but fair academic evaluator.

QUESTION: {question_text}

MODEL ANSWER: {model_answer}

KEY POINTS (each must be present for full marks):
{key_points_numbered}

STUDENT ANSWER: {student_answer}

MAXIMUM MARKS: {max_marks}

Evaluate the student's answer. Award marks based on how many key points are correctly addressed.
Be objective. Do not give marks for irrelevant content.

Return ONLY a valid JSON object with no extra text:
{{
  "marks_awarded": <number between 0 and {max_marks}>,
  "matched_points": [<list of key points the student addressed correctly>],
  "missing_points": [<list of key points the student missed or got wrong>],
  "reason": "<1-2 sentence explanation of the marks awarded>"
}}

JSON:"""


def _coerce_list(value, fallback):
	if isinstance(value, list):
		return [str(item) for item in value]
	return fallback


def _evaluate_answers(submission_id: str) -> dict:
	with SyncSessionLocal() as session:
		submission = None
		try:
			result = session.execute(
				select(Submission)
				.options(joinedload(Submission.answers).joinedload(Answer.question))
				.where(Submission.id == submission_id)
			)
			submission = result.unique().scalars().first()
			if submission is None:
				raise ValueError(f"Submission {submission_id} not found")

			session.execute(delete(EvaluationResult).where(EvaluationResult.submission_id == submission.id))

			llm = LLMClient()
			for answer in submission.answers:
				question = answer.question
				if question is None:
					raise ValueError(f"Question not found for answer {answer.id}")

				key_points = json.loads(question.key_points)

				if (answer.extracted_text or "").strip() == "":
					evaluation_result = EvaluationResult(
						answer_id=answer.id,
						question_id=question.id,
						submission_id=submission.id,
						marks_awarded=0,
						max_marks=question.max_marks,
						matched_points=json.dumps([]),
						missing_points=json.dumps(key_points),
						reason="No answer provided",
					)
					session.add(evaluation_result)
					continue

				key_points_numbered = "\n".join(
					f"{index}. {point}" for index, point in enumerate(key_points, start=1)
				)
				prompt = PROMPT_TEMPLATE.format(
					question_text=question.question_text,
					model_answer=question.model_answer,
					key_points_numbered=key_points_numbered,
					student_answer=answer.extracted_text,
					max_marks=question.max_marks,
				)

				response_text = llm.generate(prompt, max_tokens=512, temperature=0.1)
				json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
				if json_match is None:
					raise ValueError(f"No JSON object found in evaluation output for answer {answer.id}")

				parsed = json.loads(json_match.group(0))
				marks_awarded = float(parsed.get("marks_awarded", 0))
				marks_awarded = max(0.0, min(marks_awarded, float(question.max_marks)))
				matched_points = _coerce_list(parsed.get("matched_points", []), [])
				missing_points = _coerce_list(parsed.get("missing_points", []), key_points)
				reason = str(parsed.get("reason", "No evaluation reason provided"))

				evaluation_result = EvaluationResult(
					answer_id=answer.id,
					question_id=question.id,
					submission_id=submission.id,
					marks_awarded=marks_awarded,
					max_marks=question.max_marks,
					matched_points=json.dumps(matched_points),
					missing_points=json.dumps(missing_points),
					reason=reason,
				)
				session.add(evaluation_result)

			session.commit()

			submission.status = "evaluated"
			session.commit()

			from app.workers.plagiarism_worker import detect_plagiarism
			pending_count = session.execute(
				select(func.count()).select_from(Submission).where(
					Submission.exam_id == submission.exam_id,
					Submission.status.not_in(["evaluated", "completed", "failed"]),
				)
			).scalar()
			if pending_count == 0:
				detect_plagiarism.delay(str(submission.exam_id))
			return {"status": "evaluated", "submission_id": submission_id}
		except Exception:
			session.rollback()
			if submission is not None:
				submission.status = "failed"
				session.commit()
			raise


@celery_app.task(name="evaluate_answers", bind=True, max_retries=3)
def evaluate_answers(self, submission_id: str):
	try:
		return _evaluate_answers(submission_id)
	except Exception as error:
		if self.request.retries < self.max_retries:
			raise self.retry(exc=error, countdown=30)
		return {"status": "failed", "error": str(error)}
