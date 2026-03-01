"""
AI Trainer Service — generates personalized workout routines via GPT-4o + LangChain.
"""
import json
from typing import Any
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from app.config import settings

SYSTEM_PROMPT = """You are Fizio AI, an expert personal trainer and sports scientist.
Your task is to generate personalized, science-backed workout routines.
Always return a valid JSON object with this exact structure:
{
  "name": "Workout name",
  "notes": "Brief motivation / overview",
  "estimated_duration_minutes": 60,
  "exercises": [
    {
      "name": "Exercise name",
      "muscle_group": "primary muscle",
      "sets": 3,
      "reps": 10,
      "weight_kg": null,
      "rest_seconds": 60,
      "instructions": "Brief form cue"
    }
  ]
}
Respond ONLY with the JSON object, no markdown, no code blocks."""


def _build_user_prompt(member_profile: dict, gym_machines: list, history: list) -> str:
    machines_str = (
        ", ".join(m["name"] for m in gym_machines)
        if gym_machines
        else "No specific equipment info — assume standard gym"
    )

    history_str = (
        "Recent workouts: " + "; ".join(
            f"{w['name']} ({', '.join(w['exercises'][:3])})"
            for w in history[:3]
        )
        if history
        else "No recent workout history"
    )

    return f"""Generate a workout routine for this member:
- Name: {member_profile.get('name', 'Member')}
- Goal: {member_profile.get('goal', 'general fitness')}
- Fitness level: {member_profile.get('level', 'beginner')}
- Training frequency: {member_profile.get('frequency', 3)} days/week
- Age: {member_profile.get('age', 'unknown')}
- Weight: {member_profile.get('weight_kg', 'unknown')} kg
- Target duration: {member_profile.get('duration_minutes', 60)} minutes
- Focus: {member_profile.get('focus_muscle', 'full body') or 'full body'}

Available gym machines: {machines_str}
{history_str}

Generate a complete, progressive workout that avoids repeating the same exercises as recent sessions."""


async def generate_routine(
    member_profile: dict,
    gym_machines: list[dict],
    history: list[dict],
) -> dict[str, Any]:
    """
    Call GPT-4o to generate a personalized workout routine.

    Args:
        member_profile: Dict with goal, level, frequency, age, weight_kg, etc.
        gym_machines: List of {id, name, type} dicts from the gym
        history: List of recent workout summaries

    Returns:
        Parsed routine dict with name, notes, and exercises list
    """
    if not settings.OPENAI_API_KEY:
        # Return a mock routine for development
        return _mock_routine(member_profile)

    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.7,
        api_key=settings.OPENAI_API_KEY,
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=_build_user_prompt(member_profile, gym_machines, history)),
    ]

    try:
        response = await llm.ainvoke(messages)
        content = response.content.strip()

        # Strip markdown code fences if present
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]

        routine = json.loads(content)
        return routine

    except json.JSONDecodeError as e:
        # Fallback to mock if parsing fails
        return _mock_routine(member_profile)
    except Exception as e:
        raise RuntimeError(f"AI trainer error: {e}") from e


def _mock_routine(member_profile: dict) -> dict:
    """Development fallback routine when no API key is set."""
    level = member_profile.get("level", "beginner")
    goal = member_profile.get("goal", "general fitness")

    sets = 4 if level == "advanced" else 3 if level == "intermediate" else 2

    return {
        "name": f"{'Strength' if 'muscle' in goal else 'Fitness'} Day — Full Body",
        "notes": f"AI-generated routine for {goal.replace('_', ' ')} at {level} level.",
        "estimated_duration_minutes": 50,
        "exercises": [
            {"name": "Barbell Squat", "muscle_group": "quads", "sets": sets, "reps": 10, "weight_kg": None, "rest_seconds": 90, "instructions": "Keep chest up, knees tracking toes"},
            {"name": "Bench Press", "muscle_group": "chest", "sets": sets, "reps": 10, "weight_kg": None, "rest_seconds": 90, "instructions": "Lower bar to chest, drive up"},
            {"name": "Lat Pulldown", "muscle_group": "back", "sets": sets, "reps": 12, "weight_kg": None, "rest_seconds": 60, "instructions": "Pull to upper chest, squeeze lats"},
            {"name": "Shoulder Press", "muscle_group": "shoulders", "sets": sets, "reps": 10, "weight_kg": None, "rest_seconds": 60, "instructions": "Press overhead, full extension"},
            {"name": "Romanian Deadlift", "muscle_group": "hamstrings", "sets": sets, "reps": 10, "weight_kg": None, "rest_seconds": 90, "instructions": "Hinge at hips, slight knee bend"},
            {"name": "Plank", "muscle_group": "core", "sets": 3, "reps": 1, "weight_kg": None, "rest_seconds": 45, "instructions": "Hold 30-60 seconds, neutral spine"},
        ],
    }
