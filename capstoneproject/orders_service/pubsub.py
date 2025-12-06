from google.cloud import pubsub_v1
import os

publisher = pubsub_v1.PublisherClient()
PROJECT_ID = os.getenv("GCP_PROJECT", "test-project")

def publish_event(topic_name: str, data: str):
    topic_path = publisher.topic_path(PROJECT_ID, topic_name)
    publisher.publish(topic_path, data=data.encode("utf-8"))

def publish_order_created(order_id: str):
    publish_event("order.created", order_id)

def publish_order_completed(order_id: str):
    publish_event("order.completed", order_id)

def publish_order_cancelled(order_id: str):
    publish_event("order.cancelled", order_id)