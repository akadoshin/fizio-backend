import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.core.security import decode_token
from app.models.user import Member

security = HTTPBearer()


async def get_current_member(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Member:
    token = credentials.credentials
    payload = decode_token(token)
    member_id = payload.get("sub")

    if not member_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    result = await db.execute(
        select(Member).where(Member.id == uuid.UUID(member_id))
    )
    member = result.scalar_one_or_none()

    if not member or not member.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Member not found or inactive",
        )

    return member


async def get_current_gym_owner(
    current_member: Member = Depends(get_current_member),
) -> Member:
    if not current_member.is_gym_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Gym owner access required",
        )
    return current_member
