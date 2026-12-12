import redis
import json

from app.config import REDIS_CONFIG, CACHE_TTL


redis_client = redis.Redis(**REDIS_CONFIG)


def get_cache(key: str):
    data = redis_client.get(key)
    return json.loads(data) if data is not None else None


def set_cache(key: str, value, ttl: int = CACHE_TTL):
    redis_client.set(
        key,
        json.dumps(value),
        ex=ttl
    )


def delete_cache(key: str):
    redis_client.delete(key)