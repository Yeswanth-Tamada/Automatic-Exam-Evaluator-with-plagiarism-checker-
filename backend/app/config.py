from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
	DATABASE_URL: str
	SECRET_KEY: str
	ALGORITHM: str
	ACCESS_TOKEN_EXPIRE_MINUTES: int
	REDIS_URL: str
	GOOGLE_APPLICATION_CREDENTIALS: str
	OPENROUTER_API_KEY: str
	OPENROUTER_MODEL: str = "deepseek/deepseek-chat"
	OPENROUTER_TIMEOUT: int = 300
	STORAGE_BASE_PATH: str

	model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8")

settings = Settings()
