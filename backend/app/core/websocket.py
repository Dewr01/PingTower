import asyncio, json
from fastapi import APIRouter, WebSocket
from redis.asyncio import Redis
from backend.app.core.config import get_settings
from backend.app.services.ws_events import CHANNEL

router = APIRouter()


async def _get_redis() -> Redis:
    return Redis.from_url(get_settings().redis_url)


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    r = await _get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe(CHANNEL)
    try:
        async for message in pubsub.listen():
            if message is None:
                await asyncio.sleep(0.05);
                continue
            if message.get("type") != "message":
                continue
            data = message.get("data")
            if isinstance(data, (bytes, bytearray)):
                data = data.decode("utf-8")
            await ws.send_text(data)
    finally:
        await pubsub.unsubscribe(CHANNEL)
        await r.close()
