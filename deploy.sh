#!/bin/bash
DOCKER_CONTAINER_NAME="sphinx"
# Ensure that Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Define the environment file (default is .env)
ENV_FILE=${1:-.env}

# Check if the specified .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "The specified environment file ($ENV_FILE) is missing. Please ensure the file exists."
    exit 1
fi

# Export the ENV_FILE variable to be used in docker-compose
export ENV_FILE

# Stop and remove any existing container with the name 'sphinx' (if any)
echo "Stopping and removing existing container (if any)..."
sudo docker stop $DOCKER_CONTAINER_NAME || true
sudo docker rm $DOCKER_CONTAINER_NAME || true
sudo docker-compose down || true  # Stops and removes the container gracefully

# Pull the latest image for the base image if needed
echo "Pulling the latest base image for the bot..."
sudo docker pull python:3.11-slim

# Build and run the container using Docker Compose
echo "Building Docker container using Docker Compose with $ENV_FILE..."
sudo ENV_FILE="$ENV_FILE" docker-compose up --build -d

# Wait for the container to fully initialize
echo "Waiting for the container to start..."
sleep 5

# Verify if the container is running
echo "Checking if the container is running..."
sudo docker ps | grep $DOCKER_CONTAINER_NAME > /dev/null

if [ $? -eq 0 ]; then
    echo "$DOCKER_CONTAINER_NAME is up and running!"
else
    echo "Failed to start the container."
    exit 1
fi

## Show the logs of the running container
#echo "Displaying logs from the bot container:"
#sudo docker-compose logs -f sphinx
