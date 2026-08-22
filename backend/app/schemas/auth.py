from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID

class UserResponse(BaseModel):
    id: UUID
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    language: str = "en"
    is_guest: bool = False
    created_at: Optional[datetime] = None
    
class RegisterRequest(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    password: str

UserCreate = RegisterRequest
    
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

UserLogin = LoginRequest
    
class GuestRequest(BaseModel):
    device_id: Optional[str] = None

GuestCreate = GuestRequest
    
class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserResponse] = None

Token = AuthResponse

