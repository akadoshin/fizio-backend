import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class QueueStatus(str, enum.Enum):
    waiting = "waiting"
    called = "called"
    using = "using"
    done = "done"
    cancelled = "cancelled"


class MachineQueue(Base):
    __tablename__ = "machine_queue"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    machine_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("machines.id"), nullable=False, index=True
    )
    member_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("members.id"), nullable=False, index=True
    )

    position: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        Enum(QueueStatus, name="queue_status"), default=QueueStatus.waiting
    )

    joined_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    called_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    estimated_wait_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    machine: Mapped["Machine"] = relationship("Machine", back_populates="queue_entries")
    member: Mapped["Member"] = relationship("Member")

    def __repr__(self) -> str:
        return f"<Queue #{self.position} machine={self.machine_id} member={self.member_id}>"
