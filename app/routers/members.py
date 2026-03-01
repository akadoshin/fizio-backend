from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import Member
from app.schemas.user import MemberResponse, MemberUpdate, MemberOnboarding
from app.core.deps import get_current_member

router = APIRouter(prefix="/members", tags=["members"])


@router.get("/me", response_model=MemberResponse)
async def get_me(current_member: Member = Depends(get_current_member)):
    return current_member


@router.put("/me", response_model=MemberResponse)
async def update_me(
    body: MemberUpdate,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(current_member, field, value)
    db.add(current_member)
    await db.flush()
    await db.refresh(current_member)
    return current_member


@router.post("/me/onboarding", response_model=MemberResponse)
async def complete_onboarding(
    body: MemberOnboarding,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    current_member.goal = body.goal
    current_member.level = body.level
    current_member.frequency = body.frequency
    current_member.age = body.age
    current_member.weight_kg = body.weight_kg
    current_member.height_cm = body.height_cm
    current_member.onboarding_complete = True

    db.add(current_member)
    await db.flush()
    await db.refresh(current_member)
    return current_member
