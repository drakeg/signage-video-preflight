import argparse
import csv
import json
import sys
import subprocess
from pathlib import Path
from .templates import render_report
from .core import load_json, validate_profile, mediainfo_version, scan, profile_digest

def safe_cell(value):
    value = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    # Spreadsheet formula injection, including leading whitespace/control characters.
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value

def main(argv=None):
    parser = argparse.ArgumentParser(description="Metadata checks only; never verifies playback.")
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="New output directory; must not exist")
    parser.add_argument("--customer", default="Video delivery", help="Customer or integrator name printed on report")
    parser.add_argument("--input-dir", type=Path, help="Nonrecursive directory of MP4 files; alternative to explicit files")
    parser.add_argument("media", nargs="*", type=Path, help="MP4 files (no directories)")
    args = parser.parse_args(argv)
    try:
        profile = validate_profile(load_json(args.profile))
        if not args.customer.strip() or len(args.customer) > 200:
            raise ValueError("Customer name must contain 1–200 characters")
        if bool(args.input_dir) == bool(args.media):
            raise ValueError("Specify either --input-dir or MP4 files")
        if args.input_dir:
            root = args.input_dir.resolve(strict=True)
            candidates = sorted(p for p in root.iterdir() if p.suffix.lower() == ".mp4")
            if any(p.is_symlink() for p in candidates):
                raise ValueError("Symlink inputs are not permitted in directory mode")
        else:
            candidates = args.media
        if not candidates:
            raise ValueError("No MP4 files found")
        paths = [p.resolve(strict=True) for p in candidates]
        if any(not p.is_file() or p.suffix.lower() != ".mp4" for p in paths):
            raise ValueError("Only existing MP4 files are accepted")
        if len(set(paths)) != len(paths) or len({p.name for p in paths}) != len(paths):
            raise ValueError("Duplicate input or basename; use unique filenames")
        version = mediainfo_version()
        result = {"profile": profile, "profile_sha256": profile_digest(profile), "mediainfo_version": version,
                  "playback_verification": "not performed", "files": [scan(p, profile) for p in paths]}
        html = render_report(result, args.customer.strip())
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "findings.html").write_text(html, encoding="utf-8")
        (args.output / "findings.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        fields = ["file", "profile_id", "profile_version", "profile_sha256", "rule", "status", "observed", "expected", "source", "reason", "playback_verification"]
        with (args.output / "findings.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for item in result["files"]:
                for finding in item["findings"]:
                    row = {**finding, "file": item["file"], "profile_id": profile["id"], "profile_version": profile["version"], "profile_sha256": result["profile_sha256"], "playback_verification": item["playback_verification"]}
                    writer.writerow({key: safe_cell(value) for key, value in row.items()})
        print(f"Metadata preflight: {len(paths)} file(s). Playback not performed. Output: {args.output}")
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Preflight error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
