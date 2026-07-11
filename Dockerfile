# syntax=docker/dockerfile:1

# Use a pinned Python version (3.11 LTS for discord.py + asyncpraw)
FROM python:3.11-slim-bookworm

WORKDIR /projects/Sphinx

# Build deps: gcc is needed for Pillow/easy-pil wheels on slim-bookworm.
# We delete the apt lists at the end of this RUN to keep the layer small.
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first so Python deps cache as a separate, stable layer
COPY requirements.txt ./
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

# Copy application source
COPY . .

# Inject the bot's tokens at build time without storing them in any image layer.
# Build host runs:
#   docker buildx build \
#     --secret id=sphinx_env,src=./.env \
#     -t <registry>/<repo>:<tag> --push .
# The .env file is mounted into /run/secrets/sphinx_env ONLY for this RUN step,
# then copied into the image as .env (mode 0600). The mount is gone after the
# layer is built; the COPY command shows in `docker history` but its contents
# do not.
RUN --mount=type=secret,id=sphinx_env \
    if [ -f /run/secrets/sphinx_env ]; then \
        cp /run/secrets/sphinx_env ./.env; \
        chmod 600 ./.env; \
    else \
        echo "ERROR: --secret id=sphinx_env not provided. Aborting build." >&2; \
        exit 1; \
    fi

# Non-root user matching the securityContext in deployment.yaml (UID 1000)
RUN useradd --create-home --shell /bin/bash sphinx \
    && chown -R sphinx:sphinx /projects/Sphinx
USER sphinx

CMD ["python", "main.py"]