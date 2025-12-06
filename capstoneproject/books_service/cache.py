import redis
import os
import json
REDIS_HOST = os.getenv("REDIS_HOST", "redis")

redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def cache_book(book_id, data):
    redis_client.setex(f"book:{book_id}", 3600, json.dumps(data))

def get_cached_book(book_id):
    val = redis_client.get(f"book:{book_id}")
    return json.loads(val) if val else None

def cache_book_list(key, data):
    redis_client.setex(f"books:list:{key}", 900, json.dumps(data))

def get_cached_book_list(key):
    val = redis_client.get(f"books:list:{key}")
    return json.loads(val) if val else None

def cache_categories(key, data):
    redis_client.setex(f"categories:all", 86400, json.dumps(data))

def get_cached_categories(key):
    val = redis_client.get(f"categories:all")
    return json.loads(val) if val else None