from google.cloud import pubsub_v1
import os

PUBSUB_EMULATOR_HOST = os.getenv("PUBSUB_EMULATOR_HOST")
publisher = pubsub_v1.PublisherClient()

def publish_user_registered(user_id: str, email: str):
    topic_path = publisher.topic_path("test-project", "user.registered")
    data = f"{user_id}|{email}".encode("utf-8")
    publisher.publish(topic_path, data=data)