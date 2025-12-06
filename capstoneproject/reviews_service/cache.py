import redis
import os
import json

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def cache_book_reviews(book_id, page, data):
    redis_client.setex(f"reviews:book:{book_id}:page:{page}", 600, json.dumps(data))

def get_cached_book_reviews(book_id, page):
    val = redis_client.get(f"reviews:book:{book_id}:page:{page}")
    return json.loads(val) if val else None

def cache_review_summary(book_id, data):
    redis_client.setex(f"reviews:summary:{book_id}", 900, json.dumps(data))

def get_cached_review_summary(book_id):
    val = redis_client.get(f"reviews:summary:{book_id}")
    return json.loads(val) if val else None

def cache_user_reviews(user_id, page, data):
    redis_client.setex(f"reviews:user:{user_id}:page:{page}", 600, json.dumps(data))

def get_cached_user_reviews(user_id, page):
    val = redis_client.get(f"reviews:user:{user_id}:page:{page}")
    return json.loads(val) if val else None