import json
import redis.asyncio as aioredis

from app.core.config import settings

HISTORY_KEY = "conversation:history"

# RPUSH  → append to end of list
# LRANGE → fetch items (LRANGE key 0 -1 = all, LRANGE key -20 -1 = last 20)
# LTRIM  → trim list to max size


async def get_redis() -> aioredis.Redis:
    return aioredis.from_url(settings.redis_url, decode_responses=True)


async def get_history() -> list[dict]:
    r = await get_redis()
    messages = await r.lrange(HISTORY_KEY, -settings.conversation_history_limit, -1)
    await r.aclose()
    return [json.loads(m) for m in messages]


async def save_message(role: str, content: str) -> None:
    r = await get_redis()
    message = json.dumps({"role": role, "content": content})
    await r.rpush(HISTORY_KEY, message)
    await r.ltrim(HISTORY_KEY, -settings.conversation_history_limit, -1)
    await r.aclose()


async def clear_history() -> None:
    r = await get_redis()
    await r.delete(HISTORY_KEY)
    await r.aclose()
