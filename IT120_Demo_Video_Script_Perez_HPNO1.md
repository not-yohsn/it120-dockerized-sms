# IT 120 Final - Demo Video Script
John Joseph Perez | HPNO1 | Dockerized Django SMS App + Strategy Pattern

Record your screen with narration. Target 8 to 12 minutes. This covers all 17 demonstration points in the brief, in order. Speak naturally; each line is a talking point, not a script to read word for word.

Before recording: have the project folder open, Docker Desktop running, and VS Code open on the code. Run `docker compose down` first so you can show a clean build.

---

## Part A - System and Design Pattern (points 1 to 7)

**1. Introduce the system (30s)**
"This is a Django web application that sends SMS messages. A user enters a recipient number and a message, the app validates the input, sends it through a selected provider, and records every attempt in a message history. For this final project I containerized it with Docker and added a software design pattern."

**2 and 3. Identify the pattern and why (45s)**
"The design pattern I used is the **Strategy pattern**, a behavioral pattern. It defines a family of interchangeable behaviors, puts each in its own class, and lets the app choose one at runtime. I chose it because sending an SMS can be done more than one way, through the TextBee gateway, or by logging to the console for development. These are interchangeable behaviors with the same input and output, which is exactly what Strategy is for."

**4. Show the architecture / diagram (30s)**
Open the documentation PDF to Figure 2 (the Strategy diagram).
"The context, the view calling send_sms, delegates to an SMSProvider. SMSProvider is the interface, and TextBeeProvider and ConsoleProvider are the two interchangeable strategies. get_provider picks one based on a setting."

**5. Show the source code (1 min)**
Open `sms_app/sms_service.py`.
"Here is `SMSProvider`, the abstract strategy interface with one method, send. `TextBeeProvider` implements it by calling the TextBee API. `ConsoleProvider` implements it by logging the message. `get_provider` reads SMS_PROVIDER from settings and returns the matching strategy, and `send_sms` is the context entry point the view calls, it just delegates."

**6. Demonstrate the pattern working (1 min)**
"The active provider is set in the .env file. Right now SMS_PROVIDER is console."
In the browser at http://localhost:8000, send a message. Then show the web container logs in Docker Desktop.
"When I send a message, the ConsoleProvider strategy runs, you can see the `[ConsoleProvider]` line in the logs, and the record is saved. To switch to real sending I would change SMS_PROVIDER to textbee, with no change to the view. That is the Strategy pattern, behavior swapped by configuration."

**7. Explain the benefit (20s)**
"This keeps the view simple and lets me add a new provider without touching existing code, which follows the Open/Closed Principle and makes the app easier to maintain and test."

---

## Part B - Docker Implementation (points 8 to 17)

**8. Explain containerization and why Docker (30s)**
"Containerization packages the app and everything it needs into an image that runs the same way anywhere. I use Docker so the app and its PostgreSQL database run as isolated, portable containers instead of me installing Python and a database by hand."

**9. Present the Dockerfile (45s)**
Open `Dockerfile`.
"The Dockerfile starts from python:3.12-slim, installs the dependencies from requirements.txt, copies the source, and runs an entrypoint script that waits for the database, applies migrations, and starts Gunicorn."

**10. Build the image / 11. Run with Compose (1 min)**
In the terminal: `docker compose up --build -d`
"This builds the web image and starts two services, the web app and PostgreSQL, defined in docker-compose.yml. I open the compose file and point out the two services, the port mapping, the volume, and the environment variables."

**12. Show running containers (20s)**
`docker compose ps` and `docker ps`
"Both containers are up, sms_web and sms_db."

**13. Port mapping and browser (30s)**
"The compose file maps host port 8000 to the container. I open http://localhost:8000 and the app loads, that is the browser reaching the web container through the mapped port."

**14. Volume and persistence (40s)**
Show Docker Desktop Volumes (pgdata), or `docker volume ls`.
"The database data is stored in the pgdata named volume. Even if I stop and remove the containers, the data persists in this volume. To prove it I can send a message, run docker compose down without -v, start again, and the history is still there."

**15. Container lifecycle (40s)**
Run a few: `docker logs sms_web`, `docker inspect sms_web`, `docker stop sms_web`, `docker start sms_web`.
"These are the lifecycle commands, viewing logs, inspecting, stopping, and starting a container."

**16. App and database communicate (30s)**
Show the web logs: "Connection to db succeeded" and the migrations applied.
"The web container reaches the database by the service name db over the Compose network. The logs show the connection succeeded and the migrations ran in PostgreSQL, and the history page reads its records from that database."

**17. Advantages and limitations (30s)**
"Advantages: Docker makes the app portable and consistent, easy to set up with one command, and keeps the app and database isolated. Limitations: there is a learning curve, images use disk space, and for very simple apps it can be more setup than needed."

---

## Closing (15s)
"To summarize, the app uses the Strategy pattern to choose an SMS provider at runtime, and it is fully containerized with Docker Compose running the Django app and a PostgreSQL database with persistent storage. Thank you."

Then `docker compose down` to stop everything.
