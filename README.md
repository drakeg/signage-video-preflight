# Digital Signage Video Preflight

[![Python](https://img.shields.io/badge/Python-3.12%20tested-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![MediaInfo](https://img.shields.io/badge/MediaInfo-25.04-226B87)](https://github.com/MediaArea/MediaInfo) [![CI](https://github.com/drakeg/signage-video-preflight/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/signage-video-preflight/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/drakeg/signage-video-preflight)](LICENSE) [![Release](https://img.shields.io/github/v/release/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/releases) [![Issues](https://img.shields.io/github/issues/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/signage-video-preflight)](https://github.com/drakeg/signage-video-preflight/pulls)

Local metadata screening for small AV integrators receiving customer MP4 deliveries. Identify departures from an approved player/firmware/use-case profile before scheduling on-device checks. A metadata match is **not** playback certification.

## Sprint 1 quick start
Install Python 3.12+ and MediaInfo CLI **25.04** (Debian 13 package `mediainfo=25.04-1`). FFmpeg is optional and used exclusively to generate synthetic test media. No Python dependencies are required for Sprint 1.

```sh
sh scripts/fixtures.sh
python3 -m preflight --profile profiles/fictional-player.json --output reports/demo fixtures/*.mp4
python3 -m unittest discover -s tests -v
```

Use a new output directory per run. JSON and spreadsheet-safe CSV contain one row per rule with observed/expected values, source, reason and playback state. Exit 0 means the report was generated, not that the videos matched; exit 2 means a CLI/profile/output error. Missing/ambiguous/multi-track fields are unknown, not inferred. A varying frame rate cannot establish constant-rate compatibility. MediaInfo parsing is local; no media is copied, uploaded, transcoded or played. Do not commit customer videos, profiles containing confidential information, or reports.

See [fictional profile](docs/FIXTURE-PROFILE.md), [pilot hypothesis](docs/PILOT.md), [license notices](notices/README.md), [Sprint plan](SPRINTS.md) and [security](SECURITY.md).

Sprint 2 adds customer-branded printable Jinja HTML, Compose and actual screen/print QA. No web application, playlist deployment, billing or hosting is authorized.
