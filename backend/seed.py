"""
Run once to seed a default teacher account:
  python seed.py
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.services.auth_service import get_user_by_email, get_password_hash
from app.models.user import User

async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # Teacher account — always reset password so hash scheme stays in sync
        user = await get_user_by_email(db, "teacher@example.com")
        if not user:
            db.add(User(
                email="teacher@example.com",
                hashed_password=get_password_hash("password123"),
                full_name="Test Teacher",
                role="teacher",
                is_active=True,
            ))
            print("Created teacher@example.com  (password: password123)")
        else:
            user.hashed_password = get_password_hash("password123")
            print("Reset password for teacher@example.com  (password: password123)")

        await db.commit()

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed())
