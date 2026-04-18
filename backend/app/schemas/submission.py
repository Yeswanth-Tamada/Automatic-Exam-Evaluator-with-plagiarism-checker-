from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class SubmissionOut(BaseModel):
	id: UUID
	exam_id: UUID
	student_id: UUID
	file_path: str
	status: str
	uploaded_at: datetime

	model_config = ConfigDict(from_attributes=True)
