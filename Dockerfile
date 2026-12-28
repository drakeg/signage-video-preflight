FROM python:3.10-slim

# Install MediaInfo (offline-ready if pre-downloaded)
ENV MEDIAINFO_VERSION=25.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        mediainfo="${MEDIAINFO_VERSION}" \
        ffmpeg && \
    apt-get purge -y --auto-remove && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy pyproject.toml and install deps
COPY ./pyproject.toml .
RUN pip wheel --no-cache-dir --no-deps . -d /deps-wheel && \
    pip install --no-cache-dir /deps-wheel/*.whl

COPY ./preflight /app/preflight

USER appuser

WORKDIR /app
CMD ["python", "-m", "preflight"]
