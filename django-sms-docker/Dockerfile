# Dockerfile - builds the Django SMS application image.
FROM python:3.12-slim

# Keep Python output unbuffered and skip .pyc files inside the container.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# netcat lets the entrypoint wait until the PostgreSQL service is ready.
RUN apt-get update \
    && apt-get install -y --no-install-recommends netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source.
COPY . .

# Make the startup script executable.
RUN chmod +x entrypoint.sh

# The container port the application listens on (mapped to the host in Compose).
EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
