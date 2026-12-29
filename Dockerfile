FROM python:3.10-slim

# Install MediaInfo 25.04 (Debian 12/Bookworm official build)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        mediainfo=25.04-1 \
        ffmpeg && \
    apt-get purge -y --auto-remove && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Create non-root appuser before copying sources
RUN useradd --create-home --shell /bin/bash --uid 1000 appuser

COPY --chown=appuser:appuser ./pyproject.toml .
RUN pip wheel --no-cache-dir --no-deps . -d /deps-wheel && \
    pip install --no-cache-dir /deps-wheel/*.whl

COPY --chown=appuser:appuser ./preflight /app/preflight

USER appuser

WORKDIR /app
CMD ["python", "-m", "preflight"]
