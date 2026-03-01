import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class MachineType(str, enum.Enum):
    cardio = "cardio"
    strength = "strength"
    free_weights = "free_weights"
    functional = "functional"
    stretching = "stretching"


class MachineStatus(str, enum.Enum):
    free = "free"
    busy = "busy"
    reserved = "reserved"
    maintenance = "maintenance"


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    gym_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("gyms.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    machine_type: Mapped[str] = mapped_column(
        Enum(MachineType, name="machine_type"), nullable=False
    )
    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    nfc_tag_id: Mapped[str | None] = mapped_column(
        String(255), unique=True, nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(
        Enum(MachineStatus, name="machine_status"), default=MachineStatus.free
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    location_description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    position_x: Mapped[float | None] = mapped_column(nullable=True)
    position_y: Mapped[float | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    gym: Mapped["Gym"] = relationship("Gym", back_populates="machines")
    queue_entries: Mapped[list["MachineQueue"]] = relationship(
        "MachineQueue", back_populates="machine"
    )

    def __repr__(self) -> str:
        return f"<Machine {self.name} [{self.status}]>"
