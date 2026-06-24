#!/bin/bash
set -e

DOCKER_IMAGE_NAME="sphinx"
DOCKER_CONTAINER_NAME="sphinx"
DOCKERFILE_PATH="./Dockerfile"
REQUIREMENTS_PATH="./requirements.txt"
ENV_FILE_PATH="./.env.prod"
PROJECT_DIR="$(dirname "$0")"

for file in "$DOCKERFILE_PATH" "$REQUIREMENTS_PATH" "$ENV_FILE_PATH"; do
    if [ ! -f "$PROJECT_DIR/$file" ]; then
        echo "$file not found"
        exit 1
    fi
done

echo "Pulling the latest changes..."
git pull origin master

echo "Building Docker image..."
sudo docker build -t "$DOCKER_IMAGE_NAME" -f "$DOCKERFILE_PATH" "$PROJECT_DIR" .

echo "Stopping and removing previous container..."
sudo docker stop "$DOCKER_CONTAINER_NAME" 2>/dev/null || true
sudo docker rm "$DOCKER_CONTAINER_NAME" 2>/dev/null || true

echo "Running Docker container..."
sudo docker run -d \
    --name "$DOCKER_CONTAINER_NAME" \
    --env-file "$ENV_FILE_PATH" \
    --restart unless-stopped \
    "$DOCKER_IMAGE_NAME"

echo "Cleaning up dangling images..."
sudo docker image prune -f

if sudo docker ps | grep -q "$DOCKER_CONTAINER_NAME"; then
    echo "$DOCKER_CONTAINER_NAME is up and running!"
else
    echo "Failed to start the container."
    exit 1
fi

echo "Deployment completed successfully!"
