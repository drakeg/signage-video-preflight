"""Strict versioned profiles and conservative MediaInfo JSON interpretation."""
import hashlib
import html
import json
import math
import re
import subprocess
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = {
    "container": ("General", "Format", str),
    "video_codec": ("Video", "Format", str),
    "width": ("Video", "Width", int),
    "height": ("Video", "Height", int),
    "frame_rate": ("Video", "FrameRate", float),
    "frame_rate_mode": ("Video", "FrameRate_Mode", str),
    "audio_codec": ("Audio", "Format", str),
    "audio_channels": ("Audio", "Channels", int),
    "audio_sample_rate": ("Audio", "SamplingRate", int),
}
PIN = "25.04"

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()

def valid_number(value, kind):
    if type(value) not in ((int,) if kind is int else (int, float)):
        return False
    return 0 < value <= 1_000_000 and math.isfinite(value)

def source_ok(value):
    if not nonempty(value):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        return False

def validate_profile(p):
    keys = {"schema_version", "id", "version", "player_model", "firmware", "use_case", "approval", "rules"}
    if not isinstance(p, dict) or set(p) != keys or type(p["schema_version"]) is not int or p["schema_version"] != 1:
        raise ValueError("Profile must contain exactly the schema v1 fields")
    for key in ("id", "version", "player_model", "firmware", "use_case", "approval"):
        if not nonempty(p[key]):
            raise ValueError(f"Invalid profile {key}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", p["id"]) or not re.fullmatch(r"\d+\.\d+\.\d+", p["version"]):
        raise ValueError("Profile ID must be a slug and version must be x.y.z")
    if p["approval"] not in {"fictional-demo", "operator-approved"}:
        raise ValueError("Profile approval must be fictional-demo or operator-approved")
    if not isinstance(p["rules"], dict) or set(p["rules"]) != set(FIELDS):
        raise ValueError("Every supported rule must appear exactly once")
    for name, rule in p["rules"].items():
        kind = FIELDS[name][2]
        keys = {"allowed", "source"} | ({"tolerance"} if name == "frame_rate" else set())
        if not isinstance(rule, dict) or set(rule) != keys or not source_ok(rule["source"]):
            raise ValueError(f"{name}: invalid rule or source URL")
        allowed = rule["allowed"]
        if not isinstance(allowed, list) or not allowed or not all(nonempty(v) if kind is str else valid_number(v, kind) for v in allowed):
            raise ValueError(f"{name}: invalid allowed values")
        normalized = [v.casefold() if isinstance(v, str) else v for v in allowed]
        if len(set(normalized)) != len(normalized):
            raise ValueError(f"{name}: duplicate allowed value")
        if name == "frame_rate" and (type(rule["tolerance"]) not in (float, int) or not 0 <= rule["tolerance"] <= 0.1):
            raise ValueError("Frame rate tolerance must be between 0 and 0.1 fps")
    return p

@dataclass(frozen=True)
class Finding:
    rule: str
    status: str
    observed: object
    expected: object
    source: str
    reason: str

def parse_value(raw, kind):
    if kind is str:
        return raw if nonempty(raw) else None
    if isinstance(raw, str) and re.fullmatch(r"\d+" if kind is int else r"\d+(\.\d+)?", raw):
        try:
            raw = kind(raw)
        except ValueError:
            return None
    return raw if valid_number(raw, kind) else None

def check(profile, metadata, error=None):
    tracks = metadata.get("media", {}).get("track") if isinstance(metadata, dict) and isinstance(metadata.get("media"), dict) else None
    if not isinstance(tracks, list) or not all(isinstance(t, dict) and isinstance(t.get("@type"), str) for t in tracks):
        tracks = []
        error = error or "Missing or malformed track metadata"
    outcomes = []
    for name, (track_type, field, kind) in FIELDS.items():
        rule = profile["rules"][name]
        expected = {"allowed": rule["allowed"]}
        if name == "frame_rate":
            expected["tolerance_fps"] = rule["tolerance"]
        relevant = [t for t in tracks if t.get("@type") == track_type]
        raw = [t.get(field) for t in relevant]
        observed = raw[0] if len(raw) == 1 else raw or None
        status, reason = "unknown", error or ""
        if not reason:
            if len(relevant) != 1:
                reason = f"Expected exactly one {track_type} track; found {len(relevant)}"
            elif (value := parse_value(raw[0], kind)) is None:
                reason = "Missing or ambiguous metadata value"
            elif name == "frame_rate" and str(relevant[0].get("FrameRate_Mode", "")).upper() != "CFR":
                reason = "Nominal rate alone cannot establish a constant frame rate"
            else:
                if kind is str:
                    match = value.casefold() in [v.casefold() for v in rule["allowed"]]
                elif name == "frame_rate":
                    match = any(abs(value - v) <= rule["tolerance"] + 1e-9 for v in rule["allowed"])
                else:
                    match = value in rule["allowed"]
                status = "match" if match else "mismatch"
                reason = "Allowed value" if match else "Outside allowed values"
        outcomes.append(Finding(name, status, observed, expected, rule["source"], reason))
    return [asdict(o) for o in outcomes]

def mediainfo_version():
    result = subprocess.run(["mediainfo", "--Version"], capture_output=True, text=True, check=True, timeout=10)
    if not re.search(r"\bv" + re.escape(PIN) + r"\b", result.stdout):
        raise ValueError(f"MediaInfo {PIN} required; found {result.stdout.strip()}")
    return PIN

def scan(path, profile):
    try:
        result = subprocess.run(["mediainfo", "--Output=JSON", str(path.resolve())],
                                capture_output=True, check=True, timeout=30)
        metadata = json.loads(result.stdout, object_pairs_hook=unique)
        findings = check(profile, metadata)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        findings = check(profile, {}, f"Metadata extraction failed ({type(exc).__name__})")
    return {"file": path.name, "playback_verification": "not performed", "findings": findings}

def profile_digest(profile):
    return hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
