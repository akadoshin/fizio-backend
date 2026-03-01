import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.models.machine import Machine, MachineStatus
from app.models.user import Member
from app.core.deps import get_current_member

router = APIRouter(prefix="/machines", tags=["machines"])


class MachineCreate(BaseModel):
    name: str
    machine_type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    nfc_tag_id: Optional[str] = None
    location_description: Optional[str] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None


class MachineResponse(BaseModel):
    id: uuid.UUID
    gym_id: uuid.UUID
    name: str
    machine_type: str
    brand: Optional[str] = None
    nfc_tag_id: Optional[str] = None
    status: str
    is_active: bool
    location_description: Optional[str] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None

    model_config = {"from_attributes": True}


class MachineStatusUpdate(BaseModel):
    status: str


@router.get("", response_model=List[MachineResponse])
async def list_machines(
    gym_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    result = await db.execute(
        select(Machine).where(Machine.gym_id == gym_id, Machine.is_active == True)
    )
    return result.scalars().all()


@router.post("", response_model=MachineResponse, status_code=201)
async def create_machine(
    body: MachineCreate,
    gym_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    machine = Machine(
        gym_id=gym_id,
        name=body.name,
        machine_type=body.machine_type,
        brand=body.brand,
        nfc_tag_id=body.nfc_tag_id,
        location_description=body.location_description,
        position_x=body.position_x,
        position_y=body.position_y,
    )
    db.add(machine)
    await db.flush()
    await db.refresh(machine)
    return machine


@router.patch("/{machine_id}/status", response_model=MachineResponse)
async def update_machine_status(
    machine_id: uuid.UUID,
    body: MachineStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    result = await db.execute(select(Machine).where(Machine.id == machine_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    try:
        machine.status = MachineStatus(body.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {body.status}")

    db.add(machine)
    await db.flush()
    await db.refresh(machine)
    return machine


@router.get("/nfc/{tag_id}", response_model=MachineResponse)
async def get_machine_by_nfc(
    tag_id: str,
    db: AsyncSession = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    result = await db.execute(select(Machine).where(Machine.nfc_tag_id == tag_id))
    machine = result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found for this NFC tag")
    return machine
