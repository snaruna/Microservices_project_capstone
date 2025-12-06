import redis
import time
from fastapi import HTTPException
import os

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

LIMITS = {
    "unauthenticated": (20, 60),
    "authenticated": (100, 60),
    "admin": (500, 60),
}

def rate_limit(key: str, limit: int, period: int):
    count = redis_client.get(key)
    if count and int(count) >= limit:
        raise HTTPException(429, "Too Many Requests")
    pipe = redis_client.pipeline()
    pipe.incr(key, 1)
    pipe.expire(key, period)
    pipe.execute()