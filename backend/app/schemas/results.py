from typing import List
from uuid import UUID
from pydantic import BaseModel, ConfigDict, field_validator
import json

class QuestionOut(BaseModel):
	question_number: int
	max_marks: int

class EvaluationResultOut(BaseModel):
	id: UUID
	question_id: UUID
	question_number: int
	marks_awarded: float
	max_marks: int
	matched_points: List[str]
	missing_points: List[str]
	reason: str
	model_config = ConfigDict(from_attributes=True)

	@field_validator("matched_points", "missing_points", mode="before")
	@classmethod
	def parse_json_string(cls, v):
		if isinstance(v, str):
			try:
				return json.loads(v)
			except Exception:
				return []
		return v

class StudentResultOut(BaseModel):
	student_id: UUID
	roll_number: str
	full_name: str
	total_marks_awarded: float
	total_max_marks: int
	percentage: float
	evaluation_results: List[EvaluationResultOut]

class PlagiarismReportOut(BaseModel):
	id: UUID
	question_id: UUID
	question_number: int
	submission_a_id: UUID
	submission_b_id: UUID
	student_a_name: str
	student_b_name: str
	risk_score: float
	risk_level: str
	semantic_similarity: float
	lexical_overlap: float

class ExamResultsSummary(BaseModel):
	exam_id: UUID
	exam_title: str
	total_students: int
	completed_students: int
	average_percentage: float
	questions: List[QuestionOut]
	student_results: List[StudentResultOut]
	plagiarism_reports: List[PlagiarismReportOut]
