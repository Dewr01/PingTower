import json
from redis import Redis
from backend.app.core.config import get_settings

CHANNEL = "ws:status_updates"


def _redis() -> Redis:
    return Redis.from_url(get_settings().redis_url)


def publish_status_update(payload: dict):
    r = _redis()
    r.publish(CHANNEL, json.dumps(payload))
