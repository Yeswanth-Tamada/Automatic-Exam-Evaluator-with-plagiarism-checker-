import difflib
import logging
import re
from itertools import combinations

from sqlalchemy import delete, select

from app.database import SyncSessionLocal
from app.models.answer import Answer
from app.models.plagiarism_report import PlagiarismReport
from app.models.question import Question
from app.models.submission import Submission
from app.utils.embedding_client import EmbeddingClient
from app.workers.celery_app import celery_app


logger = logging.getLogger(__name__)


def _tokenize_words(text: str) -> list[str]:
	return re.findall(r"\b\w+\b", text.lower())


def _build_ngrams(tokens: list[str], n: int) -> set[str]:
	if len(tokens) < n:
		return set()
	return {" ".join(tokens[index:index + n]) for index in range(len(tokens) - n + 1)}


def compute_lexical_overlap(text_a: str, text_b: str) -> float:
	tokens_a = set(_tokenize_words(text_a))
	tokens_b = set(_tokenize_words(text_b))
	union = tokens_a | tokens_b
	if not union:
		return 0.0
	return float(len(tokens_a & tokens_b) / len(union))


def compute_rare_phrase_overlap(text_a: str, text_b: str) -> float:
	tokens_a = _tokenize_words(text_a)
	tokens_b = _tokenize_words(text_b)
	ngrams_a = _build_ngrams(tokens_a, 2) | _build_ngrams(tokens_a, 3)
	ngrams_b = _build_ngrams(tokens_b, 2) | _build_ngrams(tokens_b, 3)
	denominator = max(len(ngrams_a), len(ngrams_b))
	if denominator == 0:
		return 0.0
	shared = ngrams_a & ngrams_b
	return float(len(shared) / denominator)


def compute_shared_error_score(text_a: str, text_b: str) -> float:
	tokens_a = _tokenize_words(text_a)
	tokens_b = _tokenize_words(text_b)
	sequences_a = _build_ngrams(tokens_a, 5)
	sequences_b = _build_ngrams(tokens_b, 5)
	has_shared_sequence = bool(sequences_a & sequences_b)
	sequence_ratio = difflib.SequenceMatcher(None, text_a, text_b).ratio()
	if has_shared_sequence:
		return min(1.0, 0.5 + 0.5 * sequence_ratio)
	return float(sequence_ratio)


def compute_risk_level(score: float) -> str:
	if score > 0.85:
		return "HIGH"
	if score > 0.65:
		return "MEDIUM"
	return "LOW"


def _detect_plagiarism(exam_id: str) -> dict:
	with SyncSessionLocal() as session:
		try:
			submissions_result = session.execute(
				select(Submission).where(
					Submission.exam_id == exam_id,
					Submission.status.in_(["evaluated", "completed"]),
				)
			)
			submissions = submissions_result.scalars().all()

			if len(submissions) < 2:
				logger.info("Skipping plagiarism detection for exam %s: fewer than 2 evaluated submissions", exam_id)
				for submission in submissions:
					submission.status = "completed"
				session.commit()
				return {"status": "skipped", "exam_id": exam_id}

			questions_result = session.execute(
				select(Question).where(Question.exam_id == exam_id).order_by(Question.question_number.asc())
			)
			questions = questions_result.scalars().all()

			question_ids = [question.id for question in questions]
			if question_ids:
				session.execute(delete(PlagiarismReport).where(PlagiarismReport.question_id.in_(question_ids)))

			embedding_client = EmbeddingClient()
			evaluated_submission_ids = {submission.id for submission in submissions}

			for question in questions:
				answers_result = session.execute(
					select(Answer).where(Answer.question_id == question.id)
				)
				all_answers = answers_result.scalars().all()
				filtered_answers = [
					answer for answer in all_answers
					if answer.submission_id in evaluated_submission_ids and (answer.extracted_text or "").strip()
				]

				if len(filtered_answers) < 2:
					continue

				texts = [answer.extracted_text.strip() for answer in filtered_answers]
				embeddings = embedding_client.get_embeddings_batch(texts)

				for left_index, right_index in combinations(range(len(filtered_answers)), 2):
					answer_a = filtered_answers[left_index]
					answer_b = filtered_answers[right_index]
					text_a = texts[left_index]
					text_b = texts[right_index]

					semantic_sim = embedding_client.cosine_similarity(
						embeddings[left_index],
						embeddings[right_index],
					)
					lexical = compute_lexical_overlap(text_a, text_b)
					rare_phrase = compute_rare_phrase_overlap(text_a, text_b)
					shared_error = compute_shared_error_score(text_a, text_b)
					risk_score = 0.4 * semantic_sim + 0.2 * lexical + 0.2 * rare_phrase + 0.2 * shared_error
					risk_level = compute_risk_level(risk_score)

					if risk_score <= 0.3:
						continue

					report = PlagiarismReport(
						question_id=question.id,
						submission_a_id=answer_a.submission_id,
						submission_b_id=answer_b.submission_id,
						semantic_similarity=semantic_sim,
						lexical_overlap=lexical,
						rare_phrase_overlap=rare_phrase,
						shared_error_score=shared_error,
						risk_score=risk_score,
						risk_level=risk_level,
					)
					session.add(report)

			session.commit()

			for submission in submissions:
				submission.status = "completed"

			session.commit()
			return {"status": "plagiarism_done", "exam_id": exam_id}
		except Exception as error:
			session.rollback()
			logger.exception("Plagiarism detection failed for exam %s", exam_id)
			raise error


@celery_app.task(name="detect_plagiarism", bind=True, max_retries=2)
def detect_plagiarism(self, exam_id: str):
	try:
		return _detect_plagiarism(exam_id)
	except Exception as error:
		logger.exception("Retrying plagiarism detection for exam %s", exam_id)
		if self.request.retries < self.max_retries:
			raise self.retry(exc=error, countdown=30)
		return {"status": "failed", "error": str(error)}
