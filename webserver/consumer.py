import pika
import pika.exceptions
import time
import json

class QueueConsumer:
    def __init__(self, host, queue_name, repository, max_retries=10, retry_delay= 3):
        self.queue_name = queue_name
        self.repository = repository
        self.connection = None
        self.channel = None

        for attempt in range(1, max_retries + 1):
            try:
                self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=host))
                self.channel = self.connection.channel()
                self.channel.queue_declare(queue=self.queue_name, durable=True)
                print(f"Connected to RabbitMQ. Listening on '{self.queue_name}'.'")
                break
            except pika.exceptions.AMQPConnectionError:
                print(f"Failed to connect to RabbitMQ, retrying... ({attempt}/{max_retries}).")
                time.sleep(retry_delay)
            else:
                raise RuntimeError("Failed to connect to RabbitMQ after several attempts.")

    def _on_message(self, ch, method, properties, body):
        try:
            notice = json.loads(body)
            is_alarm = self.repository.save_or_update(notice)
            if is_alarm:
                print(f"ALARM: notice {notice.get('entity_id')} has been updated!")
                ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"Error processing the message: {e}")

    def start_consuming(self):
        self.channel.basic_consume(queue=self.queue_name, on_message_callback=self._on_message)
        print("Waiting for messages...")
        self.channel.start_consuming()
