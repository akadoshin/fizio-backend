"""
Notifications Service — push notification placeholders.
Integrate with Expo Push API or FCM as needed.
"""
import httpx
from typing import Optional


EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"


async def send_push(
    expo_token: str,
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> dict:
    """Send a push notification via Expo Push API."""
    payload = {
        "to": expo_token,
        "sound": "default",
        "title": title,
        "body": body,
        "data": data or {},
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            EXPO_PUSH_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        return response.json()


async def notify_your_turn(expo_token: str, machine_name: str) -> dict:
    """Notify member it's their turn on the machine."""
    return await send_push(
        expo_token=expo_token,
        title="¡Es tu turno! 💪",
        body=f"{machine_name} está lista para ti.",
        data={"type": "queue_turn"},
    )


async def notify_queue_position(expo_token: str, position: int, machine_name: str) -> dict:
    """Notify member of their position in queue."""
    return await send_push(
        expo_token=expo_token,
        title="Cola actualizada",
        body=f"Posición #{position} en {machine_name}",
        data={"type": "queue_update", "position": position},
    )


async def notify_workout_reminder(expo_token: str, member_name: str) -> dict:
    """Send daily workout reminder."""
    return await send_push(
        expo_token=expo_token,
        title=f"¡Hora de entrenar, {member_name}! 🔥",
        body="Tu rutina de hoy te está esperando.",
        data={"type": "workout_reminder"},
    )
