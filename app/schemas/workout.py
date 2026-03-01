import uuid
from datetime import datetime
from pydantic import BaseModel
from typing import Optional, List


class ExerciseSchema(BaseModel):
    name: str
    muscle_group: Optional[str] = None
    sets: int = 3
    reps: int = 10
    weight_kg: Optional[float] = None
    rest_seconds: int = 60
    order: int = 0
    notes: Optional[str] = None
    machine_id: Optional[uuid.UUID] = None


class WorkoutCreate(BaseModel):
    name: str
    notes: Optional[str] = None
    exercises: List[ExerciseSchema] = []


class WorkoutResponse(BaseModel):
    id: uuid.UUID
    member_id: uuid.UUID
    name: str
    notes: Optional[str] = None
    ai_generated: bool
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    created_at: datetime
    exercises: List["ExerciseResponse"] = []

    model_config = {"from_attributes": True}


class ExerciseResponse(BaseModel):
    id: uuid.UUID
    name: str
    muscle_group: Optional[str] = None
    sets: int
    reps: int
    weight_kg: Optional[float] = None
    rest_seconds: int
    order: int
    sets_completed: Optional[int] = None
    reps_completed: Optional[int] = None
    weight_used_kg: Optional[float] = None

    model_config = {"from_attributes": True}


class GenerateRoutineRequest(BaseModel):
    override_goal: Optional[str] = None
    duration_minutes: Optional[int] = 60
    focus_muscle: Optional[str] = None
