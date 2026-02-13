import json
import os
import signal
import sys
from datetime import datetime
import time
import logging
import pika
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "user_activity_events"

app = FastAPI()

connection = None
channel = None


class UserActivityEvent(BaseModel):
    user_id: int
    event_type: str = Field(..., example="page_view")
    timestamp: datetime
    metadata: dict


def connect_rabbitmq(retries=10, delay=3):
    global connection, channel

    for attempt in range(1, retries + 1):
        try:
            params = pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                heartbeat=600,
                blocked_connection_timeout=300,
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)

            logging.info("Connected to RabbitMQ")
            return

        except pika.exceptions.AMQPConnectionError:
            logging.warning(
                f"RabbitMQ not ready (attempt {attempt}/{retries}), retrying..."
            )
            time.sleep(delay)

    raise RuntimeError("Failed to connect to RabbitMQ after retries")

@app.on_event("startup")
def startup():
    try:
        connect_rabbitmq()
    except Exception as e:
        print("RabbitMQ connection failed at startup:", e)



@app.on_event("shutdown")
def shutdown():
    if connection and connection.is_open:
        connection.close()

@app.get("/health")
def health():
    if connection and connection.is_open:
        return {"status": "ok", "rabbitmq": "connected"}
    return {"status": "degraded", "rabbitmq": "disconnected"}


@app.post("/api/v1/events/track", status_code=202)
def track_event(event: UserActivityEvent):
    try:
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(event.dict(), default=str),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        return {"message": "Event accepted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
