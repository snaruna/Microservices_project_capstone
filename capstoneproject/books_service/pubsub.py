from google.cloud import pubsub_v1
import os

publisher = pubsub_v1.PublisherClient()

PROJECT_ID = os.getenv("GCP_PROJECT", "test-project")

def publish_event(topic_name: str, data: str):
    topic_path = publisher.topic_path(PROJECT_ID, topic_name)
    publisher.publish(topic_path, data=data.encode("utf-8"))

def publish_book_created(book_id: str):
    publish_event("book.created", book_id)

def publish_book_updated(book_id: str):
    publish_event("book.updated", book_id)

def publish_stock_low(book_id: str):
    publish_event("book.stock_low", book_id)