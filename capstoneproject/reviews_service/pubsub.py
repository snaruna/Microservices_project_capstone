from google.cloud import pubsub_v1
import os

publisher = pubsub_v1.PublisherClient()
PROJECT_ID = os.getenv("GCP_PROJECT", "test-project")

def publish_event(topic_name: str, data: str):
    topic_path = publisher.topic_path(PROJECT_ID, topic_name)
    publisher.publish(topic_path, data=data.encode("utf-8"))

def publish_review_created(review_id: str):
    publish_event("review.created", review_id)

def publish_review_updated(review_id: str):
    publish_event("review.updated", review_id)

def publish_review_deleted(review_id: str):
    publish_event("review.deleted", review_id)