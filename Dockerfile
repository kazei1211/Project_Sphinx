# syntax=docker/dockerfile:1

# Use a specific Python version pinned in requirements
FROM python:3.11-slim-bookworm

WORKDIR /projects/Sphinx

# Install runtime dependencies in one layer
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements first for better Docker layer caching
COPY requirements.txt ./

# Install Python dependencies with pinned versions
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

# Copy application code
COPY . .

# Drop privileges to a non-root user
RUN useradd --create-home --shell /bin/bash sphinx \
    && chown -R sphinx:sphinx /projects/Sphinx
USER sphinx

CMD ["python", "main.py"]
