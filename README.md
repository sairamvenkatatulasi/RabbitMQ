# Event-Driven User Activity Tracking System

## Project Overview
This project implements a **scalable, event-driven backend system** for tracking user activities such as login, logout, and page views.  
The system uses **RabbitMQ** for asynchronous communication between services, ensuring loose coupling, scalability, and resilience.

The architecture follows a **Producer–Consumer pattern**, where the API service publishes events to a message queue and a separate consumer service processes and stores them in a MySQL database.

---

## Architecture Overview

**Flow:**

Producer API → RabbitMQ → Consumer Service → MySQL

### Components
- **Producer Service**  
  FastAPI-based REST API that accepts user activity events and publishes them to RabbitMQ.

- **RabbitMQ**  
  Message broker used for asynchronous event delivery.

- **Consumer Service**  
  Background worker that consumes events from RabbitMQ and persists them into MySQL.

- **MySQL Database**  
  Stores processed user activity events.

- **Docker Compose**  
  Orchestrates all services for one-command setup.

---

## Tech Stack
- Python 3.11
- FastAPI
- RabbitMQ
- MySQL 8
- Docker & Docker Compose
- pytest (automated testing)

---

## Setup Instructions

### Prerequisites
- Docker
- Docker Compose

### Start the system
```bash
docker-compose up --build
This will start:

Producer API

Consumer Service

RabbitMQ

MySQL

API Documentation
POST /api/v1/events/track
Description:
Receives a user activity event and publishes it to RabbitMQ.

Request Body:

{
  "user_id": 123,
  "event_type": "page_view",
  "timestamp": "2024-10-27T10:00:00",
  "metadata": {
    "page": "/home"
  }
}
Responses:

202 Accepted – Event successfully published

400 Bad Request – Invalid payload

Health Endpoints
Service	Endpoint
Producer API	GET /health
Consumer Service	GET /health
Example:

curl http://localhost:8000/health
curl http://localhost:8001/health
Database Schema
Table: user_activities
Column	Type
id	INT (Primary Key, Auto Increment)
user_id	INT
event_type	VARCHAR(50)
timestamp	DATETIME
metadata	JSON
Database is automatically initialized using db/init.sql.

Running Automated Tests
The project includes automated tests for both services.

Producer Tests
docker-compose exec producer-service pytest /tests/producer
Consumer Tests
docker-compose exec consumer-service pytest /tests/consumer
All tests run inside Docker containers, as required.

Proof of Functionality
Successful API requests returning 202 Accepted

Messages visible in RabbitMQ

Records persisted in MySQL database

Automated tests passing for producer and consumer services

(Screenshots can be added here for submission.)

Error Handling & Resilience
Input validation in Producer API

Retry logic for RabbitMQ connection

Safe message acknowledgment

Consumer does not crash on malformed messages

Graceful shutdown handling

Challenges & Solutions
Challenge: Service startup dependency issues
Solution: Implemented retry logic and Docker health checks

Challenge: Testing asynchronous message flow
Solution: Integration tests with delayed verification and health endpoints

Challenge: Windows Docker path issues
Solution: Proper volume mounting and container-based test execution