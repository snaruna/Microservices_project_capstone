import redis
import os
import json
REDIS_HOST = os.getenv("REDIS_HOST", "redis")

redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def cache_order(order_id, data):
    redis_client.setex(f"order:{order_id}", 600, json.dumps(data))

def get_cached_order(order_id):
    val = redis_client.get(f"order:{order_id}")
    return json.loads(val) if val else None

def cache_user_orders(user_id, page, data):
    redis_client.setex(f"orders:user:{user_id}:page:{page}", 300, json.dumps(data))

def get_cached_user_orders(user_id, page):
    val = redis_client.get(f"orders:user:{user_id}:page:{page}")
    return json.loads(val) if val else None