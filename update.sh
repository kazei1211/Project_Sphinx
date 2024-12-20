#!/bin/bash

# Define variables
APP_NAME="SphinxBot"
DOCKER_IMAGE_NAME="sphinx"
DOCKER_CONTAINER_NAME="sphinx"
DOCKERFILE_PATH="./Dockerfile"
REQUIREMENTS_PATH="./requirements.txt"
PROJECT_PATH="/projects/Sphinx"

# Get the environment file from the argument or default to .env
ENV_FILE_PATH=${1:-.env}

# Check if the necessary files exist
if [ ! -f "$DOCKERFILE_PATH" ]; then
    echo "Dockerfile not found at $DOCKERFILE_PATH"
    exit 1
fi

if [ ! -f "$REQUIREMENTS_PATH" ]; then
    echo "Requirements file not found at $REQUIREMENTS_PATH"
    exit 1
fi

if [ ! -f "$ENV_FILE_PATH" ]; then
    echo "Environment file not found at $ENV_FILE_PATH"
    exit 1
fi

# Change to the project directory
cd $PROJECT_PATH || { echo "Project path not found: $PROJECT_PATH"; exit 1; }

# Pull the latest changes from the Git repository
echo "Pulling the latest changes from the Git repository..."
git pull origin master || { echo "Git pull failed"; exit 1; }

# Build the Docker image
echo "Building the Docker image..."
sudo docker build -t $DOCKER_IMAGE_NAME -f $DOCKERFILE_PATH . || { echo "Docker build failed"; exit 1; }

# Stop and remove the previous container (if it exists)
echo "Stopping and removing the previous container..."
sudo docker stop $DOCKER_CONTAINER_NAME || true
sudo docker rm $DOCKER_CONTAINER_NAME || true

# Run the Docker container with the specified environment file
echo "Running the Docker container with environment file: $ENV_FILE_PATH"
sudo docker run -d \
  --name $DOCKER_CONTAINER_NAME \
  --env-file "$ENV_FILE_PATH" \
  --restart unless-stopped \
  $DOCKER_IMAGE_NAME || { echo "Docker run failed"; exit 1; }

# Verify if the container is running
echo "Checking if the container is running..."
if sudo docker ps | grep -q $DOCKER_CONTAINER_NAME; then
    echo "$DOCKER_CONTAINER_NAME is up and running!"
else
    echo "Failed to start the container."
    exit 1
fi

echo "Deployment completed successfully!"
