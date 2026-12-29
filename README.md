# Digital Signage Video Preflight

[![Python](https://img.shields.io/badge/Python-3.12%20tested-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![MediaInfo](https://img.shields.io/badge/MediaInfo-25.04-226B87)](https://github.com/MediaArea/MediaInfo) [![Jinja](https://img.shields.io/badge/Jinja-3.1.6-B41717?logo=jinja)](https://github.com/pallets/jinja) [![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](docker-compose.yml) [![CI](https://github.com/drakeg/signage-video-preflight/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/signage-video-preflight/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/drakeg/signage-video-preflight)](LICENSE) [![Release](https://img.shields.io/github/v/release/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/releases) [![Issues](https://img.shields.io/github/issues/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/pulls)

Local metadata screening for small AV integrators receiving customer MP4 deliveries. Identify departures from an approved player/firmware/use-case profile before scheduling on-device checks. A metadata match is **not** playback certification.

## Local CLI quick start
Install Python 3.12+ and MediaInfo CLI **25.04** (Debian 13 package `mediainfo=25.04-1`). FFmpeg is optional and used exclusively to generate synthetic test media. Install the pinned Python dependencies in a virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
sh scripts/fixtures.sh
python3 -m preflight --profile profiles/fictional-player.json --output reports/demo fixtures/*.mp4
python3 -m unittest discover -s tests -v
```

Use a new output directory per run. Printable customer-branded HTML, JSON and spreadsheet-safe CSV contain one row per rule with observed/expected values, source, reason and playback state. Exit 0 means the report was generated, not that the videos matched; exit 2 means a CLI/profile/output error. Missing/ambiguous/multi-track fields are unknown, not inferred. A varying frame rate cannot establish constant-rate compatibility. MediaInfo parsing is local; no media is copied, uploaded, transcoded or played. Do not commit customer videos, profiles containing confidential information, or reports.

See [fictional profile](docs/FIXTURE-PROFILE.md), [pilot hypothesis](docs/PILOT.md), [license notices](notices/README.md), [Sprint plan](SPRINTS.md) and [security](SECURITY.md).

## One-shot Docker Compose demo (synthetic input)
```sh
sh scripts/fixtures.sh  # fresh directory, FFmpeg on host
mkdir -p reports
export PREFLIGHT_UID=$(id -u) PREFLIGHT_GID=$(id -g)
docker compose run --build --rm preflight
```
Open `reports/demo/findings.html` locally and print or save as PDF in your browser. The container has no network at runtime, read-only source mounts and writes only to the report directory. First build downloads packages; no network is needed for a previously built runtime image. Set `PREFLIGHT_MEDIA`, `PREFLIGHT_PROFILE`, `PREFLIGHT_OUTPUT`, `PREFLIGHT_CUSTOMER`, and a new `PREFLIGHT_RUN` as needed. Ensure the output directory already exists and is writable by the selected non-root UID/GID. CLI supports `--input-dir` or explicit MP4s and `--customer`. Never commit customer content. See [container inventory](docs/CONTAINER-INVENTORY.md). No web application, playlist deployment, billing or hosting is authorized.
