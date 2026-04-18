from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from .config import settings

DATABASE_URL = settings.DATABASE_URL


def _get_sync_database_url(database_url: str) -> str:
	url = make_url(database_url)
	if url.drivername == "postgresql+asyncpg":
		return url.set(drivername="postgresql+psycopg2").render_as_string(hide_password=False)
	if url.drivername == "sqlite+aiosqlite":
		return url.set(drivername="sqlite").render_as_string(hide_password=False)
	return database_url


engine = create_async_engine(DATABASE_URL, echo=True, future=True)
SessionLocal = sessionmaker(
	bind=engine,
	class_=AsyncSession,
	expire_on_commit=False,
	autoflush=False,
	autocommit=False
)

sync_engine = create_engine(_get_sync_database_url(DATABASE_URL), echo=True, future=True)
SyncSessionLocal = sessionmaker(
	bind=sync_engine,
	expire_on_commit=False,
	autoflush=False,
	autocommit=False,
)

async def get_db():
	async with SessionLocal() as session:
		try:
			yield session
		finally:
			await session.close()
