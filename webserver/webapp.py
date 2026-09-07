import os
import threading
from flask import Flask, render_template, jsonify

from repository import NoticesRepository
from consumer import QueueConsumer

DB_PATH = os.environ.get("DB_PATH", "notices.db")
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
QUEUE_NAME = os.environ.get("QUEUE_NAME", "red_notices")
WEBAPP_PORT = int(os.environ.get("WEBAPP_PORT", 5001))

app = flask = Flask(__name__)
repository = NoticesRepository(DB_PATH)

@app.route("/")
def index():
    notices = repository.get_all_notices()
    return render_template("index.html", notices=notices)

@app.route("/api/notices")
def get_notices():
    notices = repository.get_all_notices()
    return jsonify(notices)

def start_consumer_thread():
    consumer = QueueConsumer(host=RABBITMQ_HOST, queue_name=QUEUE_NAME, repository=repository)
    consumer.start_consuming()

if __name__ == "__main__":
    repository.init_db()
    consumer_thread = threading.Thread(target=start_consumer_thread, daemon=True)
    consumer_thread.start()
    app.run(host="0.0.0.0", port=WEBAPP_PORT)
