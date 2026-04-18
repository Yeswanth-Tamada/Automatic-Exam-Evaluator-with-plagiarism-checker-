import os
from datetime import datetime, timezone
from pathlib import Path
from fastapi import UploadFile
from app.config import settings


def save_upload(file: UploadFile, exam_id: str, student_id: str) -> str:
	base_path = Path(settings.STORAGE_BASE_PATH) / "uploads" / exam_id / student_id
	os.makedirs(base_path, exist_ok=True)
	timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
	original_filename = Path(file.filename or "upload.bin").name
	filename = f"{student_id}_{timestamp}_{original_filename}"
	full_path = base_path / filename

	file.file.seek(0)
	with open(full_path, "wb") as output_file:
		output_file.write(file.file.read())

	return str(full_path.resolve())


def get_file_path(exam_id: str, student_id: str, filename: str) -> str:
	return str((Path(settings.STORAGE_BASE_PATH) / "uploads" / exam_id / student_id / filename).resolve())


def list_uploads(exam_id: str) -> list[str]:
	exam_upload_dir = Path(settings.STORAGE_BASE_PATH) / "uploads" / exam_id
	if not exam_upload_dir.exists():
		return []

	return [
		str(file_path.resolve())
		for file_path in exam_upload_dir.rglob("*")
		if file_path.is_file()
	]
