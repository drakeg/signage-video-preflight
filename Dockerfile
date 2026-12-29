FROM debian:13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 mediainfo=25.04-1 'python3-jinja2=3.1.6*' 'python3-markupsafe=2.1.5*' \
    && python3 -c 'from importlib.metadata import version; assert version("Jinja2")=="3.1.6"; assert version("MarkupSafe")=="2.1.5"' \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY preflight/ /app/preflight/
COPY notices/ /app/notices/
COPY LICENSE /app/LICENSE
USER 65532:65532
ENTRYPOINT ["python3", "-m", "preflight"]
