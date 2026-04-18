import re

from sqlalchemy import select

from app.database import SyncSessionLocal
from app.models.submission import Submission
from app.utils.ocr_client import GoogleVisionOCR
from app.workers.celery_app import celery_app


def _process_ocr(submission_id: str, file_path: str) -> dict:
	with SyncSessionLocal() as session:
		submission = None
		try:
			result = session.execute(select(Submission).where(Submission.id == submission_id))
			submission = result.scalars().first()
			if submission is None:
				raise ValueError(f"Submission {submission_id} not found")

			ocr = GoogleVisionOCR()
			raw_text = ocr.extract_text(file_path)

			cleaned = raw_text.strip()
			cleaned = re.sub(r"(\n\s*){3,}", "\n\n", cleaned)
			cleaned = re.sub(r"[^\x20-\x7E\n\r\t]", "", cleaned)

			submission.ocr_text = cleaned
			submission.status = "ocr_done"
			session.commit()

			from app.workers.structuring_worker import structure_answers
			structure_answers.delay(str(submission_id))
			return {"status": "ocr_done", "submission_id": submission_id}
		except Exception:
			session.rollback()
			if submission is not None:
				submission.status = "failed"
				session.commit()
			raise


@celery_app.task(name="process_ocr", bind=True, max_retries=3)
def process_ocr(self, submission_id: str, file_path: str):
	try:
		return _process_ocr(submission_id, file_path)
	except Exception as error:
		if self.request.retries < self.max_retries:
			raise self.retry(exc=error, countdown=30)
		return {"status": "failed", "error": str(error)}
