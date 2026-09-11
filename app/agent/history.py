import json
import redis.asyncio as aioredis

from app.core.config import settings
from uuid import UUID

def _history_key(session_id:UUID)->str:
    return f"conversation:{session_id}"

# RPUSH  → append to end of list
# LRANGE → fetch items (LRANGE key 0 -1 = all, LRANGE key -20 -1 = last 20)
# LTRIM  → trim list to max size


async def get_redis() -> aioredis.Redis:
    return aioredis.from_url(settings.redis_url, decode_responses=True)


async def get_history(session_id) -> list[dict]:
    r = await get_redis()
    messages = await r.lrange(_history_key(session_id), -settings.conversation_history_limit, -1)
    await r.aclose()
    return [json.loads(m) for m in messages]


async def save_message(session_id,role: str, content: str) -> None:
    r = await get_redis()
    key = _history_key(session_id)
    message = json.dumps({"role": role, "content": content})
    await r.rpush(key, message)
    await r.ltrim(key, -settings.conversation_history_limit, -1)
    await r.expire(key, 60 * 60 * 24)
    await r.aclose()


async def clear_history(session_id) -> None:
    r = await get_redis()
    key = _history_key(session_id)
    await r.delete(key)
    await r.aclose()
