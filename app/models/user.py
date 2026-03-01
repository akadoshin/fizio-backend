import uuid
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, Enum, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class FitnessGoal(str, enum.Enum):
    lose_weight = "lose_weight"
    gain_muscle = "gain_muscle"
    improve_endurance = "improve_endurance"
    maintain = "maintain"
    rehabilitation = "rehabilitation"


class FitnessLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class Member(Base):
    __tablename__ = "members"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    gym_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("gyms.id"), nullable=True
    )

    # Fitness profile
    goal: Mapped[str | None] = mapped_column(
        Enum(FitnessGoal, name="fitness_goal"), nullable=True
    )
    level: Mapped[str | None] = mapped_column(
        Enum(FitnessLevel, name="fitness_level"), nullable=True
    )
    frequency: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="Days per week"
    )
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(nullable=True)
    height_cm: Mapped[float | None] = mapped_column(nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_gym_owner: Mapped[bool] = mapped_column(Boolean, default=False)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    gym: Mapped["Gym"] = relationship("Gym", back_populates="members", foreign_keys=[gym_id])
    workouts: Mapped[list["Workout"]] = relationship("Workout", back_populates="member")

    def __repr__(self) -> str:
        return f"<Member {self.email}>"
