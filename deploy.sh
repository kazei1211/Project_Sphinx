#!/bin/bash

# Ensure that Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Define the environment file path
ENV_FILE=".env"

# Check if the .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "The .env file is missing. Please ensure the .env file is present in the project root."
    exit 1
fi

# Stop and remove any existing container with the name 'sphinx' (if any)
echo "Stopping and removing existing container (if any)..."
sudo docker-compose down

# Pull the latest image for the base image if needed
echo "Pulling the latest base image for the bot..."
sudo docker pull python:3.11-slim

# Build and run the container using Docker Compose
echo "Building Docker container using Docker Compose..."
sudo docker-compose up --build -d

# Wait for the container to fully initialize
echo "Waiting for the container to start..."
sleep 5

# Show the logs of the running container
echo "Displaying logs from the bot container:"
sudo docker-compose logs -f sphinx
