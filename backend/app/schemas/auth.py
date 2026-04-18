from typing import Optional, Literal
from uuid import UUID
from pydantic import EmailStr, ConfigDict
from pydantic import BaseModel

class UserCreate(BaseModel):
	email: EmailStr
	password: str
	full_name: str
	role: Literal["admin", "teacher"]

	model_config = ConfigDict()

class UserLogin(BaseModel):
	email: EmailStr
	password: str

class Token(BaseModel):
	access_token: str
	token_type: str = "bearer"

class TokenData(BaseModel):
	email: Optional[str] = None
	role: Optional[str] = None

class UserOut(BaseModel):
	id: UUID
	email: EmailStr
	full_name: Optional[str]
	role: str
	is_active: bool

	model_config = ConfigDict(from_attributes=True)
