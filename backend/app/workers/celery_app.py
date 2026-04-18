from celery import Celery

from app.config import settings


celery_app = Celery("eval_system")
celery_app.conf.update(
	broker_url=settings.REDIS_URL,
	result_backend=settings.REDIS_URL,
	task_serializer="json",
	result_serializer="json",
	accept_content=["json"],
	timezone="UTC",
)

from app.workers import evaluation_worker, ocr_worker, plagiarism_worker, structuring_worker  # noqa: E402,F401
