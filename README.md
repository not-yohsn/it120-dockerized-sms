# Dockerized Django SMS Application

**IT 120 - Integrative Programming and Technologies 2, Final Project**
Containerization and deployment of a web-based system using Docker, with a Software Design Pattern.

**Student:** John Joseph Perez
**Section:** HPNO1

A Django web application that sends SMS messages through a selectable provider. It is packaged with Docker and runs as two containers managed by Docker Compose: the Django web app and a PostgreSQL database.

---

## Design pattern: Strategy

The SMS-sending logic uses the **Strategy pattern** (`sms_app/sms_service.py`). `SMSProvider` is the strategy interface; `TextBeeProvider` and `ConsoleProvider` are interchangeable concrete strategies. The provider is chosen at runtime from the `SMS_PROVIDER` environment variable, and the view never knows which one is used. See the project documentation for the full write-up and diagram.

---

## Features
- Send an SMS from a web form, with phone-number validation and a live character counter.
- Message history page listing every send attempt and its status.
- Selectable SMS provider (TextBee gateway or Console) via the Strategy pattern.
- PostgreSQL database with persistent storage (Docker volume).

## Technologies
- Python 3.12, Django 6.1.2, Gunicorn
- PostgreSQL 16
- Docker and Docker Compose

---

## Prerequisites
- Docker Desktop installed and **running**.
- A copy of this folder.

## Build and run (Docker Compose)

1. Create your environment file from the template:
   ```bash
   copy .env.example .env      # Windows
   # cp .env.example .env      # macOS / Linux
   ```
   The defaults use `SMS_PROVIDER=console`, so the app runs with no SIM or API key.

2. Build the image and start both services:
   ```bash
   docker compose up --build -d
   ```

3. Open the app in a browser:
   - App form: <http://localhost:8000/>
   - History: <http://localhost:8000/history/>

The web container waits for PostgreSQL, applies migrations automatically, then serves the app with Gunicorn.

### To send real SMS (optional)
Set `SMS_PROVIDER=textbee` and your `TEXTBEE_API_KEY` (and optional `TEXTBEE_DEVICE_ID`) in `.env`, then `docker compose up --build -d` again. The TextBee app must be installed on an online Android phone.

---

## Docker container lifecycle commands

| Purpose | Command |
|---|---|
| Build and run services | `docker compose up --build -d` |
| List running containers | `docker ps` |
| List Compose services | `docker compose ps` |
| View web logs | `docker logs sms_web` |
| View all Compose logs | `docker compose logs` |
| Inspect a container | `docker inspect sms_web` |
| Stop a container | `docker stop sms_web` |
| Start a container | `docker start sms_web` |
| Stop all services | `docker compose down` |
| Stop and remove the DB volume | `docker compose down -v` |
| List images | `docker images` |

## Architecture

```
Web browser  ->  sms_web container (Django + Gunicorn, port 8000)
                      |  Docker Compose network
                      v
                 sms_db container (PostgreSQL)  ->  pgdata volume (persistent)
```

The browser connects to the web app through the mapped port `8000`. The app talks to the database over the Compose network using the service name `db`. Database data persists in the `pgdata` named volume across restarts.

---

## Running tests
```bash
docker compose exec web python manage.py test
```

## Environment variables
See `.env.example`. Secrets are read from environment variables only; no keys or passwords are committed to the repository.
