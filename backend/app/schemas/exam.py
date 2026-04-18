from typing import List
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class QuestionCreate(BaseModel):
	question_number: int
	question_text: str
	model_answer: str
	key_points: List[str]
	max_marks: int

class QuestionOut(BaseModel):
	id: UUID
	question_number: int
	question_text: str
	model_answer: str
	key_points: List[str]
	max_marks: int
	model_config = ConfigDict(from_attributes=True)

class ExamCreate(BaseModel):
	title: str
	subject: str
	total_marks: int
	questions: List[QuestionCreate]

class ExamOut(BaseModel):
	id: UUID
	title: str
	subject: str
	total_marks: int
	status: str
	teacher_id: UUID
	questions: List[QuestionOut]
	created_at: datetime
	model_config = ConfigDict(from_attributes=True)

class StudentCreate(BaseModel):
	roll_number: str
	full_name: str


class StudentOut(BaseModel):
	id: UUID
	roll_number: str
	full_name: str
	exam_id: UUID

	model_config = ConfigDict(from_attributes=True)
