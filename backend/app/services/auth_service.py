import hashlib
import bcrypt as _bcrypt_module
from datetime import datetime, timedelta, timezone
from typing import Optional, Callable
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import User
from app.schemas.auth import UserCreate
from app.config import settings
from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def _prehash(password: str) -> bytes:
	# SHA-256 digest → 32 bytes, always within bcrypt's 72-byte limit
	return hashlib.sha256(password.encode()).digest()

def get_password_hash(password: str) -> str:
	return _bcrypt_module.hashpw(_prehash(password), _bcrypt_module.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
	try:
		return _bcrypt_module.checkpw(_prehash(plain), hashed.encode())
	except Exception:
		return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
	to_encode = data.copy()
	expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
	to_encode.update({"exp": expire})
	encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
	return encoded_jwt

async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
	result = await db.execute(select(User).where(User.email == email))
	return result.scalars().first()

async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
	hashed_password = get_password_hash(user_data.password)
	user = User(
		email=user_data.email,
		hashed_password=hashed_password,
		full_name=user_data.full_name,
		role=user_data.role,
		is_active=True
	)
	db.add(user)
	await db.commit()
	await db.refresh(user)
	return user

async def authenticate_user(db: AsyncSession, email: str, password: str) -> Optional[User]:
	user = await get_user_by_email(db, email)
	if user is None:
		return None
	if not user.is_active:
		return None
	if not verify_password(password, user.hashed_password):
		return None
	return user

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
	credentials_exception = HTTPException(
		status_code=status.HTTP_401_UNAUTHORIZED,
		detail="Could not validate credentials",
		headers={"WWW-Authenticate": "Bearer"},
	)
	try:
		payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
		email: str = payload.get("sub")
		if email is None:
			raise credentials_exception
	except JWTError:
		raise credentials_exception
	user = await get_user_by_email(db, email)
	if user is None:
		raise credentials_exception
	return user

def require_role(*roles) -> Callable:
	async def role_dependency(current_user: User = Depends(get_current_user)):
		if current_user.role not in roles:
			raise HTTPException(status_code=403, detail="Insufficient permissions")
		return current_user
	return role_dependency
