#!/bin/bash
set -e

DOCKER_CONTAINER_NAME="sphinx"
PROJECT_DIR="$(dirname "$0")"
COMPOSE_FILE="$(dirname "$PROJECT_DIR")/docker-compose.yml"
ENV_FILE=${1:-.env}

if [ ! -f "$PROJECT_DIR/$ENV_FILE" ]; then
    echo "$ENV_FILE not found"
    exit 1
fi

echo "Stopping and removing existing container..."
sudo docker stop "$DOCKER_CONTAINER_NAME" 2>/dev/null || true
sudo docker rm "$DOCKER_CONTAINER_NAME" 2>/dev/null || true

echo "Building Docker container with $ENV_FILE..."
ENV_FILE="$ENV_FILE" sudo docker compose -f "$COMPOSE_FILE" up --build -d

if sudo docker ps | grep -q "$DOCKER_CONTAINER_NAME"; then
    echo "$DOCKER_CONTAINER_NAME is up and running!"
else
    echo "Failed to start the container."
    exit 1
fi
