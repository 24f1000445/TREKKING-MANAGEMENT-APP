import redis
import json

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=2,
    decode_responses=True
)

CACHE_KEY = "trekmate:treks"
CACHE_TTL = 300


def get_cached_treks():
    data = redis_client.get(CACHE_KEY)
    return json.loads(data) if data else None


def set_cached_treks(data):
    redis_client.setex(
        CACHE_KEY,
        CACHE_TTL,
        json.dumps(data)
    )


def clear_trek_cache():
    redis_client.delete(CACHE_KEY)