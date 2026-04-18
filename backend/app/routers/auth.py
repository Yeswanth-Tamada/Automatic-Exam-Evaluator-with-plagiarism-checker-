from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth import UserCreate, UserLogin, UserOut, Token
from app.services import auth_service
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
	existing = await auth_service.get_user_by_email(db, user_data.email)
	if existing:
		raise HTTPException(status_code=400, detail="Email already registered")
	user = await auth_service.create_user(db, user_data)
	return user

@router.post("/login", response_model=Token)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
	user = await auth_service.authenticate_user(db, login_data.email, login_data.password)
	if not user:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
	access_token = auth_service.create_access_token({"sub": user.email, "role": user.role}, None)
	return Token(access_token=access_token, token_type="bearer")

@router.get("/me", response_model=UserOut)
async def me(current_user=Depends(auth_service.get_current_user)):
	return current_user
