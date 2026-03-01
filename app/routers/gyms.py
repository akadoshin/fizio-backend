import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.gym import Gym
from app.models.user import Member
from app.schemas.gym import GymCreate, GymUpdate, GymResponse
from app.core.deps import get_current_member

router = APIRouter(prefix="/gyms", tags=["gyms"])


@router.post("", response_model=GymResponse, status_code=201)
async def create_gym(
    body: GymCreate,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    # Check slug uniqueness
    result = await db.execute(select(Gym).where(Gym.slug == body.slug))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Gym slug already taken",
        )

    gym = Gym(
        name=body.name,
        slug=body.slug,
        owner_id=current_member.id,
        address=body.address,
        phone=body.phone,
    )
    db.add(gym)
    await db.flush()
    await db.refresh(gym)

    # Mark member as gym owner
    current_member.is_gym_owner = True
    current_member.gym_id = gym.id
    db.add(current_member)

    return gym


@router.get("/{gym_id}", response_model=GymResponse)
async def get_gym(
    gym_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    result = await db.execute(select(Gym).where(Gym.id == gym_id))
    gym = result.scalar_one_or_none()
    if not gym:
        raise HTTPException(status_code=404, detail="Gym not found")
    return gym


@router.put("/{gym_id}", response_model=GymResponse)
async def update_gym(
    gym_id: uuid.UUID,
    body: GymUpdate,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    result = await db.execute(select(Gym).where(Gym.id == gym_id))
    gym = result.scalar_one_or_none()

    if not gym:
        raise HTTPException(status_code=404, detail="Gym not found")
    if gym.owner_id != current_member.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(gym, field, value)

    db.add(gym)
    await db.flush()
    await db.refresh(gym)
    return gym
