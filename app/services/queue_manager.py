"""
Queue Manager — Redis-backed real-time machine queue management.
"""
import json
from typing import Optional
import redis.asyncio as aioredis
from app.config import settings

_redis: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


def _queue_key(machine_id: str) -> str:
    return f"fizio:queue:{machine_id}"


def _machine_status_key(machine_id: str) -> str:
    return f"fizio:machine:status:{machine_id}"


async def enqueue_member(machine_id: str, member_id: str) -> int:
    """Add member to machine queue. Returns queue position (1-based)."""
    r = await get_redis()
    key = _queue_key(machine_id)
    await r.rpush(key, member_id)
    await r.expire(key, 86400)  # 24h TTL
    length = await r.llen(key)
    return length


async def dequeue_next(machine_id: str) -> Optional[str]:
    """Remove and return next member from queue."""
    r = await get_redis()
    key = _queue_key(machine_id)
    return await r.lpop(key)


async def get_queue(machine_id: str) -> list[str]:
    """Get ordered list of member IDs in queue."""
    r = await get_redis()
    key = _queue_key(machine_id)
    return await r.lrange(key, 0, -1)


async def remove_from_queue(machine_id: str, member_id: str) -> int:
    """Remove a specific member from queue. Returns number removed."""
    r = await get_redis()
    key = _queue_key(machine_id)
    return await r.lrem(key, 0, member_id)


async def get_queue_position(machine_id: str, member_id: str) -> Optional[int]:
    """Get 1-based position of member in queue, or None if not found."""
    queue = await get_queue(machine_id)
    try:
        return queue.index(member_id) + 1
    except ValueError:
        return None


async def set_machine_status(machine_id: str, status: str) -> None:
    r = await get_redis()
    await r.set(_machine_status_key(machine_id), status, ex=3600)


async def get_machine_status(machine_id: str) -> Optional[str]:
    r = await get_redis()
    return await r.get(_machine_status_key(machine_id))


async def get_gym_queue_snapshot(gym_id: str, machine_ids: list[str]) -> dict:
    """Get queue lengths for all machines in a gym."""
    r = await get_redis()
    snapshot = {}
    for mid in machine_ids:
        length = await r.llen(_queue_key(mid))
        status = await r.get(_machine_status_key(mid))
        snapshot[mid] = {"queue_length": length, "status": status or "unknown"}
    return snapshot
