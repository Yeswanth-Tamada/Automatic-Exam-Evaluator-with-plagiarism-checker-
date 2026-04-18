import os
import tempfile

from google.cloud import vision
from google.oauth2 import service_account
from pdf2image import convert_from_path

from app.config import settings

class GoogleVisionOCR:
	def __init__(self):
		creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS") or settings.GOOGLE_APPLICATION_CREDENTIALS
		if not creds_path or not os.path.exists(creds_path):
			raise RuntimeError("Google Vision credentials not found. Set GOOGLE_APPLICATION_CREDENTIALS.")
		os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", creds_path)
		credentials = service_account.Credentials.from_service_account_file(creds_path)
		self.client = vision.ImageAnnotatorClient(credentials=credentials)

	def extract_text_from_image(self, file_path: str) -> str:
		with open(file_path, "rb") as f:
			content = f.read()
		image = vision.Image(content=content)
		response = self.client.text_detection(image=image)
		annotation = response.full_text_annotation
		if not annotation or not annotation.text:
			raise ValueError("No text detected in image.")
		return annotation.text

	def extract_text_from_pdf(self, file_path: str) -> str:
		images = convert_from_path(file_path)
		if not images:
			raise ValueError("No pages found in PDF.")
		page_texts = []
		for image in images:
			with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_img:
				image.save(tmp_img, format="PNG")
				tmp_img_path = tmp_img.name
			try:
				page_texts.append(self.extract_text_from_image(tmp_img_path))
			finally:
				os.remove(tmp_img_path)
		return "\n\n".join(page_texts)

	def extract_text(self, file_path: str) -> str:
		ext = os.path.splitext(file_path)[1].lower()
		if ext == ".pdf":
			return self.extract_text_from_pdf(file_path)
		elif ext in {".jpg", ".jpeg", ".png"}:
			return self.extract_text_from_image(file_path)
		else:
			raise ValueError(f"Unsupported file extension for OCR: {ext}")
