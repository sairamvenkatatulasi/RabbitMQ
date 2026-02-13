import json
import os
import time
import pika
import mysql.connector
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "user_activity_events"

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "mysql"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root_password"),
    "database": os.getenv("MYSQL_DB", "user_activity_db"),
}


def connect_mysql():
    return mysql.connector.connect(**MYSQL_CONFIG)


def callback(ch, method, properties, body):
    try:
        event = json.loads(body)
        conn = connect_mysql()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO user_activities (user_id, event_type, timestamp, metadata)
            VALUES (%s, %s, %s, %s)
            """,
            (
                event["user_id"],
                event["event_type"],
                datetime.fromisoformat(event["timestamp"]),
                json.dumps(event["metadata"]),
            ),
        )

        conn.commit()
        cursor.close()
        conn.close()

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print("Error:", e)
        ch.basic_ack(delivery_tag=method.delivery_tag)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

def start_health_server():
    server = HTTPServer(("0.0.0.0", 8001), HealthHandler)
    server.serve_forever()

def main():
    # ✅ START HEALTH SERVER
    threading.Thread(
        target=start_health_server,
        daemon=True
    ).start()

    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
            print("Consumer started...")
            channel.start_consuming()
        except Exception as e:
            print("Retrying RabbitMQ connection...", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
