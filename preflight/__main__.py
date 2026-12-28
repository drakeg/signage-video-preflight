import argparse
import csv
import json
import sys
import subprocess
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from core import check, load_json, validate_profile, mediainfo_version, scan, profile_digest
from templates import HTML_TEMPLATE, BASE_CSS, render_template, safe_json

def safe_cell(value):
    value = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    # Spreadsheet formula injection, including leading whitespace/control characters.
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value

def generate_html(result, profile):
    summary = {"matches": sum(1 for f in result.get("files", []) for r in f.get("findings", []) if r.get("status") == "match"),
               "failures": sum(1 for f in result.get("files", []) for r in f.get("findings", []) if r.get("status") == "mismatch"),
               "unknowns": sum(1 for f in result.get("files", []) for r in f.get("findings", []) if r.get("status") == "unknown")}
    
    report = {
        "title": profile.get("use_case", "Signage Video Preflight"),
        "company": profile.get("approval", ""),
        "client": None,
        "metadata": {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "profile_id": profile.get("id"),
            "profile_version": profile.get("version"),
            "file_count": len(result.get("files", []))
        },
        "summary": summary,
        "files": result.get("files", []),
        "findings": [],
        "disclaimer": "This is a metadata screening tool only. Actual playback verification not performed."
    }
    
    for f in result.get("files", []):
        report["findings"].extend(f.get("findings", []))
    
    return render_template(HTML_TEMPLATE, {"report": report}, [BASE_CSS])

def main(argv=None):
    parser = argparse.ArgumentParser(description="Metadata checks only; never verifies playback.")
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="New output directory; must not exist")
    parser.add_argument("--format", choices=["json", "csv", "html"], default="json",
                        help="Output format (default: json)")
    parser.add_argument("media", nargs="+", type=Path, help="MP4 files (no directories)")
    args = parser.parse_args(argv)
    try:
        profile = validate_profile(load_json(args.profile))
        paths = [p.resolve(strict=True) for p in args.media]
        if any(not p.is_file() or p.suffix.lower() != ".mp4" for p in paths):
            raise ValueError("Only existing MP4 files are accepted")
        if len(set(paths)) != len(paths) or len({p.name for p in paths}) != len(paths):
            raise ValueError("Duplicate input or basename; use unique filenames")
        version = mediainfo_version()
        result = {"profile": profile, "profile_sha256": profile_digest(profile), "mediainfo_version": version,
                  "playback_verification": "not performed", "files": [scan(p, profile) for p in paths]}
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "findings.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        
        if args.format == "csv":
            fields = ["file", "profile_id", "profile_version", "profile_sha256", "rule", "status", "observed", "expected", "source", "reason", "playback_verification"]
            with (args.output / "findings.csv").open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                for item in result["files"]:
                    for finding in item["findings"]:
                        row = {**finding, "file": item["file"], "profile_id": profile["id"], 
                               "profile_version": profile["version"], "profile_sha256": result["profile_sha256"], 
                               "playback_verification": item["playback_verification"]}
                        writer.writerow({key: safe_cell(value) for key, value in row.items()})
        elif args.format == "html":
            html_content = generate_html(result, profile)
            (args.output / "findings.html").write_text(html_content, encoding="utf-8")
        else:  # json or csv
            fields = ["file", "profile_id", "profile_version", "profile_sha256", "rule", "status", "observed", "expected", "source", "reason", "playback_verification"]
            with (args.output / "findings.csv").open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                for item in result["files"]:
                    for finding in item["findings"]:
                        row = {**finding, "file": item["file"], "profile_id": profile["id"], 
                               "profile_version": profile["version"], "profile_sha256": result["profile_sha256"], 
                               "playback_verification": item["playback_verification"]}
                        writer.writerow({key: safe_cell(value) for key, value in row.items()})
        
        formats = [f for f in ("json", "csv") if args.format not in (None, ["html"])]
        format_str = ", ".join(formats) + (", html" if args.format == "html" else "")
        print(f"Metadata preflight: {len(paths)} file(s). Playback not performed. Output: {args.output} ({format_str})")
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Preflight error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
