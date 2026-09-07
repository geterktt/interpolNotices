# INTERPOL RED NOTICES PIPELINE


A three-container pipeline that periodically fetches Interpol's Red Notices, queues them through RabbitMQ,
stores them in a database, and displays them on a live and updating web page while flagging any previously-seen notice
that comes back with a changed dataset as an alarm.

## Overview:
<img width="4382" height="4388" alt="image" src="https://github.com/user-attachments/assets/56783d9f-de22-47c8-999b-a4a6ad2454d2" />


- Container A (fetcher): Polls Interpol's Red Notices API on a timer and publishes each notice as separate message to a RabbitMQ queue.
- Container B (webserver): Consumes the queue, saves each notice to a SQLite database, flags updates to existing notices as alarms, and serves a web page showing all notices with timestamps live updating every few seconds.
- Container C (rabbitmq): Is the message broker connecting the two.


### Tech Stack
- Python 3.12
- pika - RabbitMQ Client
- curl_cffi - HTTP Client that mimics real browser's TLS fingerprint (see Design Decisions below why used instead of "requests")
- Flask - Web Server and JSON API
- sqlite3 - Database
- Docker

#### How to Run
<pre>
  git clone https://github.com/geterktt/interpolNotices
  cd interpolNotices
  cp .env.example .env
  docker-compose up --build
</pre>
Then open http://localhost:5001 (or whichever port WEB_PORT is set to)

RabbitMQ management UI is available at http://localhost:15672(guest/guest) if wanted to inspect queue directly

### Configuration

| Variable | Used By | Purpose | Default |
| :---: | :---: | :--- | :---: |
| RABBITMQ_HOST | both | host name of the RabbitMQ broker | rabbitmq | 
| QUEUE_NAME | both | queue name that notices published on | red_notices |
| INTERPOL_URL | fetcher | Interpol API endpoint | https://ws-public.interpol.int/notices/v1/red |
| POLL_INTERVAL | fetcher | seconds between fetch cycles | 60 |
| DB_PATH | webserver | Path to SQL db file | notices.db |
| WEB_PORT | webserver | Port flask listens on | 5001

### Design Decisions
- **Why `curl_cffi` instead of plain `requests`**<br>
Interpol's API is using Akamai bot protection, which blocks pythons default handshake fingerprint. `curl_cffi` mimics real browser's fingerprint (`impersonate="chrome124"`), which resolves this problem.
- **How alarm detection works**<br>
Each incoming notice's full JSON (with sorted keys) is compared against stored `raw_json` for that `entity_id`. If they differ, the row is updated and flagged as an alarm, if identical no write happens at all. This doesn't specify which row is updated, detailed field-by-field comparison would be needed for that level of detail.
- **No persistent volume on database**<br>
`notices.db` lives inside the webserver container's filesystem with no Docker volume attached, so `docker-compose down`
resets notice history. It's a simplicity choice, a named volume could be added if persistence is required across restarts.
- **Threading in the webserver**<br>
Flask's `app.run()` and the RabbitMQ consumer's `start_consuming()` both block forever, but need to run at the same time in one container. The consumer runs on backgrounds thread so it doesn't block Flask's own startup, and shuts down automatically when the main process exits.
- **Connection retry with backoff**<br>
Both the fetcher's `QueuePublisher` and the webserver's `QueueConsumer` retry their initial RabbitMQ connection several times with a delay, rather than crashing immediately. This handles the startup race where a container starts before RabbitMQ is fully ready to accept connections.

### Testing
<pre>
  python -m unittest discover tests
</pre>
Covers the core alarm-detection logic in `NoticeRepository`, a brand new notice is not an alarm, an unchanged notice is not an alarm, and a notice whose data is changed correctly is an alarm.




