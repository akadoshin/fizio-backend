from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.user import Member
from app.models.workout import Workout, WorkoutExercise
from app.models.machine import Machine
from app.schemas.workout import WorkoutCreate, WorkoutResponse, GenerateRoutineRequest
from app.core.deps import get_current_member
from app.services.ai_trainer import generate_routine

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.get("/generate", response_model=WorkoutResponse)
async def generate_ai_workout(
    request: GenerateRoutineRequest = Depends(),
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    """Generate an AI-powered workout routine based on member profile."""
    if not current_member.onboarding_complete:
        raise HTTPException(
            status_code=400,
            detail="Complete onboarding before generating a workout",
        )

    # Get gym machines if member has a gym
    machines = []
    if current_member.gym_id:
        result = await db.execute(
            select(Machine).where(
                Machine.gym_id == current_member.gym_id,
                Machine.is_active == True,
            )
        )
        machines = result.scalars().all()

    # Get recent workout history (last 5)
    history_result = await db.execute(
        select(Workout)
        .where(Workout.member_id == current_member.id)
        .options(selectinload(Workout.exercises))
        .order_by(Workout.created_at.desc())
        .limit(5)
    )
    history = history_result.scalars().all()

    # Build member profile dict
    member_profile = {
        "name": current_member.name,
        "goal": current_member.goal,
        "level": current_member.level,
        "frequency": current_member.frequency,
        "age": current_member.age,
        "weight_kg": current_member.weight_kg,
        "height_cm": current_member.height_cm,
        "override_goal": request.override_goal,
        "duration_minutes": request.duration_minutes,
        "focus_muscle": request.focus_muscle,
    }

    gym_machines_data = [
        {"id": str(m.id), "name": m.name, "type": m.machine_type}
        for m in machines
    ]

    history_data = [
        {
            "name": w.name,
            "date": w.created_at.isoformat(),
            "exercises": [e.name for e in w.exercises],
        }
        for w in history
    ]

    # Call AI service
    routine_data = await generate_routine(member_profile, gym_machines_data, history_data)

    # Persist workout
    workout = Workout(
        member_id=current_member.id,
        name=routine_data["name"],
        notes=routine_data.get("notes"),
        ai_generated=True,
        ai_metadata=routine_data,
    )
    db.add(workout)
    await db.flush()

    for i, ex in enumerate(routine_data.get("exercises", [])):
        exercise = WorkoutExercise(
            workout_id=workout.id,
            name=ex["name"],
            muscle_group=ex.get("muscle_group"),
            sets=ex.get("sets", 3),
            reps=ex.get("reps", 10),
            weight_kg=ex.get("weight_kg"),
            rest_seconds=ex.get("rest_seconds", 60),
            order=i,
        )
        db.add(exercise)

    await db.flush()
    await db.refresh(workout)

    # Load exercises
    result = await db.execute(
        select(Workout)
        .where(Workout.id == workout.id)
        .options(selectinload(Workout.exercises))
    )
    return result.scalar_one()


@router.post("", response_model=WorkoutResponse, status_code=201)
async def create_workout(
    body: WorkoutCreate,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    workout = Workout(
        member_id=current_member.id,
        name=body.name,
        notes=body.notes,
    )
    db.add(workout)
    await db.flush()

    for i, ex_data in enumerate(body.exercises):
        exercise = WorkoutExercise(
            workout_id=workout.id,
            name=ex_data.name,
            muscle_group=ex_data.muscle_group,
            sets=ex_data.sets,
            reps=ex_data.reps,
            weight_kg=ex_data.weight_kg,
            rest_seconds=ex_data.rest_seconds,
            order=i,
        )
        db.add(exercise)

    await db.flush()

    result = await db.execute(
        select(Workout)
        .where(Workout.id == workout.id)
        .options(selectinload(Workout.exercises))
    )
    return result.scalar_one()


@router.get("/history", response_model=List[WorkoutResponse])
async def get_workout_history(
    limit: int = 20,
    offset: int = 0,
    current_member: Member = Depends(get_current_member),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Workout)
        .where(Workout.member_id == current_member.id)
        .options(selectinload(Workout.exercises))
        .order_by(Workout.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return result.scalars().all()
