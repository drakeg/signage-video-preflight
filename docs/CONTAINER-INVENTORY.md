# Container inventory
The image is built from Debian 13 slim. The MediaInfo CLI package is pinned to 25.04-1. Jinja 3.1.6 and MarkupSafe 2.1.5 are pinned by upstream version in requirements.txt and Docker build (Debian packaging rebuild revisions may vary); the build asserts both runtime Python package versions. Base/OS security updates remain allowed; record the image ID and complete resolved package/version list for each tested image using:
```sh
docker compose images
docker compose run --rm --entrypoint dpkg-query preflight -W
docker compose run --rm --entrypoint python3 preflight -c 'from importlib.metadata import version; print(version("Jinja2"),version("MarkupSafe"))'
```
No FFmpeg in runtime: fixture generation is host/CI only. Source license MIT; see notices/ for dependency copyright notices, plus installed Debian package copyright files in /usr/share/doc. Full resolved image review and vulnerability screening remain a gate before customer use. No published container.

## Observed local build (2026-12-28 EST)
MacBook Pro ARM64, Docker 29.10.2, Compose v5.8.1, Python 3.13.5, verified Jinja 3.1.6 and MarkupSafe 2.1.5. Clean one-shot build/run 19.927 s; warm retest 1.299 s. [Actual resolved Debian packages](CONTAINER-PACKAGES-arm64.txt). No vulnerability scan claimed.
