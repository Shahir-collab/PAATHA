"""
Authentication, RBAC Profile, Preferences, and DPDP Privacy / Deletion APIs (SRS 5.1, 11.2).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.models.srs_domain import PrivacyRequest
from app.models.user import User

router = APIRouter()


class RegisterRequest(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    password: str = Field(..., min_length=6)
    language: str = "en"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class GuestRequest(BaseModel):
    device_id: Optional[str] = None


class PreferencesUpdateRequest(BaseModel):
    language: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    consent_flags: Optional[Dict[str, Any]] = None


class PrivacyActionRequest(BaseModel):
    request_type: str = Field(..., pattern="^(deletion|export|consent_update)$")
    notes: Optional[str] = None


def _user_dict(user: User) -> Dict[str, Any]:
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "language": user.language,
        "preferences": user.preferences or {},
        "consent_flags": user.consent_flags or {},
        "is_guest": user.is_guest,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@router.post("/register")
async def register(user_data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new passenger account and return JWT + user profile."""
    existing = (await db.execute(select(User).where(User.email == user_data.email))).scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        id=uuid.uuid4(),
        name=user_data.name or user_data.email.split("@")[0],
        email=user_data.email,
        phone=user_data.phone,
        password_hash=hash_password(user_data.password),
        role="passenger",
        language=user_data.language,
        is_guest=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": token, "token_type": "bearer", "user": _user_dict(user)}


@router.post("/login")
async def login(user_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate user with email & password and return JWT."""
    user = (
        await db.execute(select(User).where(User.email == user_data.email, User.is_deleted == False))
    ).scalars().first()
    if not user or not verify_password(user_data.password, user.password_hash or ""):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": token, "token_type": "bearer", "user": _user_dict(user)}


@router.post("/token")
async def oauth2_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """OAuth2 password token endpoint compatible with Swagger UI Authorize."""
    user = (
        await db.execute(select(User).where(User.email == form_data.username, User.is_deleted == False))
    ).scalars().first()
    if not user or not verify_password(form_data.password, user.password_hash or ""):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")

    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": token, "token_type": "bearer"}


@router.post("/guest")
async def create_guest(guest_data: Optional[GuestRequest] = None, db: AsyncSession = Depends(get_db)):
    """Create anonymous guest session token."""
    device_id = guest_data.device_id if guest_data else None
    user = User(
        id=uuid.uuid4(),
        name="Guest Traveller",
        device_id=device_id,
        role="passenger",
        is_guest=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": token, "token_type": "bearer", "user": _user_dict(user)}


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return _user_dict(current_user)


@router.patch("/preferences")
async def update_preferences(
    body: PreferencesUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.language:
        current_user.language = body.language
    if body.preferences is not None:
        merged = dict(current_user.preferences or {})
        merged.update(body.preferences)
        current_user.preferences = merged
    if body.consent_flags is not None:
        merged_c = dict(current_user.consent_flags or {})
        merged_c.update(body.consent_flags)
        current_user.consent_flags = merged_c
    await db.commit()
    return _user_dict(current_user)


@router.post("/privacy-request")
async def submit_privacy_request(
    body: PrivacyActionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Handle DPDP data export or account deletion workflow (FR-006, 9.3)."""
    req = PrivacyRequest(
        id=uuid.uuid4(),
        user_id=current_user.id,
        request_type=body.request_type,
        status="completed",
        notes=body.notes,
        processed_at=datetime.now(timezone.utc),
    )
    db.add(req)

    if body.request_type == "deletion":
        current_user.is_deleted = True
        current_user.is_active = False
        current_user.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        current_user.email = None
        current_user.phone = None
        current_user.name = "Deleted User"

    await db.commit()
    return {
        "request_id": str(req.id),
        "request_type": body.request_type,
        "status": req.status,
        "user_snapshot": _user_dict(current_user) if body.request_type == "export" else None,
    }
