import redis
import os
import hashlib
import json

REDIS_HOST = os.getenv("REDIS_HOST", "redis")

redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def cache_user(user_id, data):
    redis_client.setex(f"user:{user_id}", 3600, json.dumps(data))

def get_cached_user(user_id):
    val = redis_client.get(f"user:{user_id}")
    return json.loads(val) if val else None

def blacklist_token(token: str, exp_seconds: int):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    redis_client.setex(f"token:blacklist:{token_hash}", exp_seconds, "1")

def is_token_blacklisted(token: str):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    return redis_client.exists(f"token:blacklist:{token_hash}")