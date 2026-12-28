# Container Inventory — Signage Video Preflight

This document lists all build inputs for offline reproducibility. No external downloads occur during runtime.

## Package manifests

- `pyproject.toml` — setuptools metadata + dev dependencies (pytest, black, ruff, mypy)
- `Dockerfile` — base image and build commands
- `docker-compose.yml` — orchestration script for local QA

## Base images (explicitly pinned)

| Component | Full reference | Architecture | Offline source requirement |
|-----------|-----------------|--------------|----------------------------|
| Python runtime | `python:3.10-slim` | arm64 / amd64 | Docker Hub (no mirror fallback documented) |
| MediaInfo | `mediainfo=25.04` (via apt) | arm64 / amd64 | apt cache must be populated pre-build |

## Installed tools (from base images or explicit packages)

- Python 3.10
- MediaInfo 25.04 (strict version pin)
- FFmpeg
- pip / setuptools

## Full container inventory (docker history excerpt pattern)

```
# Base layers from python:3.10-slim
python3.10-slim

# Build-time tools (cleared after wheel creation)
apt-get install mediainfo=25.04 ffmpeg

# Dependencies installed via pip wheel
pip install /deps-wheel/*.whl

# Application code
COPY ./preflight /app/preflight

# Runtime user isolation
USER appuser
```

## Clean-install one-shot command (offline)

```bash
docker-compose up --build
```

This runs:
1. Builds image with pinned versions
2. Creates non-root user
3. Mounts read-only `/app`
4. Runs preflight on synthetic fixtures only

## License notices retained

- Python 3.10 PSF license (from base image)
- MediaInfo BSD-style (included in apt package)
- FFmpeg GPL/LGPL (included in apt package)
- Application code: MIT (see root LICENSE)

## Intended usage pattern

- **Pre-build**: Populate apt cache with exact versions, or use pre-built image
- **Runtime**: Offline container executes synthetic fixtures; no network required
- **Customer deployment**: Official published image (separate process from local QA)

## Notes for Lucas (Infrastructure)

This inventory is for customer briefing and audit. It does not constitute production approval. The $175 hypothesis includes one official Docker image publish, 25 MP4 preflight runs, and one retest.
