import uuid
import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from app.database import get_db
from app.models.queue import MachineQueue, QueueStatus
from app.models.machine import Machine, MachineStatus
from app.models.user import Member
from app.core.deps import get_current_member

router = APIRouter(prefix="/queue", tags=["queue"])

# Simple in-memory connection manager for WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, gym_id: str):
        await websocket.accept()
        if gym_id not in self.active_connections:
            self.active_connections[gym_id] = []
        self.active_connections[gym_id].append(websocket)

    def disconnect(self, websocket: WebSocket, gym_id: str):
        if gym_id in self.active_connections:
            self.active_connections[gym_id].remove(websocket)

    async def broadcast(self, gym_id: str, message: dict):
        if gym_id in self.active_connections:
            for connection in self.active_connections[gym_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


manager = ConnectionManager()


class JoinQueueRequest(BaseModel):
    machine_id: uuid.UUID


class QueueEntryResponse(BaseModel):
    id: uuid.UUID
    machine_id: uuid.UUID
    member_id: uuid.UUID
    position: int
    status: str

    model_config = {"from_attributes": True}


@router.post("/join", response_model=QueueEntryResponse)
async def join_queue(
    body: JoinQueueRequest,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    # Check machine exists
    machine_result = await db.execute(
        select(Machine).where(Machine.id == body.machine_id)
    )
    machine = machine_result.scalar_one_or_none()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    # Check if already in queue
    existing = await db.execute(
        select(MachineQueue).where(
            MachineQueue.machine_id == body.machine_id,
            MachineQueue.member_id == current_member.id,
            MachineQueue.status.in_([QueueStatus.waiting, QueueStatus.called]),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already in queue for this machine")

    # Get next position
    count_result = await db.execute(
        select(func.count(MachineQueue.id)).where(
            MachineQueue.machine_id == body.machine_id,
            MachineQueue.status.in_([QueueStatus.waiting, QueueStatus.called]),
        )
    )
    position = (count_result.scalar() or 0) + 1

    entry = MachineQueue(
        machine_id=body.machine_id,
        member_id=current_member.id,
        position=position,
    )
    db.add(entry)
    await db.flush()
    await db.refresh(entry)

    # Update machine status if was free
    if machine.status == MachineStatus.free:
        machine.status = MachineStatus.reserved
        db.add(machine)

    # Broadcast update
    await manager.broadcast(
        str(machine.gym_id),
        {"event": "queue_update", "machine_id": str(body.machine_id), "queue_length": position},
    )

    return entry


@router.delete("/leave/{machine_id}", status_code=204)
async def leave_queue(
    machine_id: uuid.UUID,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(MachineQueue).where(
            MachineQueue.machine_id == machine_id,
            MachineQueue.member_id == current_member.id,
            MachineQueue.status == QueueStatus.waiting,
        )
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Queue entry not found")

    entry.status = QueueStatus.cancelled
    db.add(entry)


@router.get("/{machine_id}", response_model=List[QueueEntryResponse])
async def get_machine_queue(
    machine_id: uuid.UUID,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(MachineQueue).where(
            MachineQueue.machine_id == machine_id,
            MachineQueue.status.in_([QueueStatus.waiting, QueueStatus.called]),
        ).order_by(MachineQueue.position)
    )
    return result.scalars().all()


@router.websocket("/ws/{gym_id}")
async def websocket_endpoint(websocket: WebSocket, gym_id: str):
    await manager.connect(websocket, gym_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back as ping/pong
            await websocket.send_json({"event": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket, gym_id)
