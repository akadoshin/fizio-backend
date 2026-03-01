import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional


class MemberBase(BaseModel):
    email: EmailStr
    name: str


class MemberCreate(MemberBase):
    password: str


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    goal: Optional[str] = None
    level: Optional[str] = None
    frequency: Optional[int] = None
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class MemberOnboarding(BaseModel):
    goal: str
    level: str
    frequency: int
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class MemberResponse(MemberBase):
    id: uuid.UUID
    gym_id: Optional[uuid.UUID] = None
    goal: Optional[str] = None
    level: Optional[str] = None
    frequency: Optional[int] = None
    is_active: bool
    onboarding_complete: bool
    created_at: datetime

    model_config = {"from_attributes": True}
