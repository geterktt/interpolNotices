import pika
import pika.exceptions
from curl_cffi import requests as cf_requests
import json
import time
import os

INTERPOL_URL = os.environ.get("INTERPOL_URL", "https://ws-public.interpol.int/notices/v1/red")
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
QUEUE_NAME = os.environ.get("QUEUE_NAME", "red_notices")
POLL_INTERVAL = int(os.environ.get("POLL_INTERVAL", 60))



class InterpolClient:
    def __init__(self, url):
        self.url = url

    def fetch_notices(self):
        response = cf_requests.get(
            self.url,
            impersonate="chrome124",
            params={"resultPerPage": 160})
        response.raise_for_status()
        data = response.json()
        return data.get("_embedded", {}).get("notices", [])

class QueuePublisher:
    def __init__(self, host, queue_name, max_retries=10, retry_delay= 3):
        self.queue_name = queue_name
        self.connection = None
        self.channel = None

        for attempt in range (1, max_retries + 1):
            try:
                self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=host))
                self.channel = self.connection.channel()
                self.channel.queue_declare(queue=self.queue_name, durable=True)
                print(f"Connected to RabbitMQ. Queue '{self.queue_name}' declared.")
                break
            except pika.exceptions.AMQPConnectionError:
                print(f"Failed to connect to RabbitMQ. Retrying... ({attempt}/{max_retries}), retrying in {retry_delay}s.")
                time.sleep(retry_delay)
        else:
            raise RuntimeError("Failed to connect to RabbitMQ after max attempts.")


    def publish(self, notice):
        self.channel.basic_publish(
            exchange="",
            routing_key=self.queue_name,
            body=json.dumps(notice),
            properties=pika.BasicProperties(delivery_mode=2))

client = InterpolClient(INTERPOL_URL)
publisher = QueuePublisher(host=RABBITMQ_HOST, queue_name=QUEUE_NAME)

while True:
    try:
        notices = client.fetch_notices()
        print(f"Fetched {len(notices)} notices.")
        for notice in notices:
            publisher.publish(notice)
        print("Published all notices to the queue.")
    except Exception as e:
        print(f"Error: {e}")
    time.sleep(POLL_INTERVAL)