import json
import re

from sqlalchemy import delete, select
from sqlalchemy.orm import joinedload

from app.database import SyncSessionLocal
from app.models.answer import Answer
from app.models.exam import Exam
from app.models.submission import Submission
from app.utils.llm_client import LLMClient
from app.workers.celery_app import celery_app


PROMPT_TEMPLATE = """You are an expert at reading scanned student answer sheets.

Below is raw text extracted via OCR from a student's answer sheet.
The exam has {n_questions} questions numbered 1 to {n_questions}.

Your job is to identify the answer written for each question.
Return ONLY a valid JSON object with no extra text, no markdown, no explanation.

Format:
{{
  "Q1": "<student's answer to question 1>",
  "Q2": "<student's answer to question 2>",
  ...
}}

Rules:
- If you cannot find an answer for a question, set its value to an empty string "".
- Do not modify or summarize the answers. Copy them as-is from the text.
- Ignore any content that is not part of any answer (e.g. student name, roll number, date).

OCR TEXT:
{ocr_text}

JSON:"""


def _structure_answers(submission_id: str) -> dict:
	with SyncSessionLocal() as session:
		submission = None
		try:
			result = session.execute(
				select(Submission)
				.options(joinedload(Submission.exam).joinedload(Exam.questions))
				.where(Submission.id == submission_id)
			)
			submission = result.unique().scalars().first()
			if submission is None:
				raise ValueError(f"Submission {submission_id} not found")

			ocr_text = submission.ocr_text or ""
			questions = sorted(submission.exam.questions, key=lambda question: question.question_number)
			n_questions = len(questions)

			prompt = PROMPT_TEMPLATE.format(n_questions=n_questions, ocr_text=ocr_text)
			response_text = LLMClient().generate(prompt)

			json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
			if json_match is None:
				raise ValueError("No JSON object found in LLaMA output")

			parsed_answers = json.loads(json_match.group(0))

			session.execute(delete(Answer).where(Answer.submission_id == submission.id))

			answers = []
			for question in questions:
				answer_text = parsed_answers.get(f"Q{question.question_number}", "")
				answer = Answer(
					submission_id=submission.id,
					question_id=question.id,
					extracted_text=answer_text,
				)
				answers.append(answer)

			session.add_all(answers)
			session.commit()

			submission.status = "structured"
			session.commit()

			from app.workers.evaluation_worker import evaluate_answers
			evaluate_answers.delay(str(submission.id))
			return {"status": "structured", "answers_count": len(answers)}
		except Exception:
			session.rollback()
			if submission is not None:
				submission.status = "failed"
				session.commit()
			raise


@celery_app.task(name="structure_answers", bind=True, max_retries=3)
def structure_answers(self, submission_id: str):
	try:
		return _structure_answers(submission_id)
	except Exception as error:
		if self.request.retries < self.max_retries:
			raise self.retry(exc=error, countdown=30)
		return {"status": "failed", "error": str(error)}
