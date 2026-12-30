"""Self-contained, accessible inspection report. No external assets or scripts."""
from collections import Counter
from datetime import datetime, timezone
import json
from jinja2 import Environment, StrictUndefined

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{{ customer }} — Video preflight</title>
<style>
:root { color-scheme: light; --ink:#172c32; --muted:#435b63; --line:#c8d4d8; --accent:#12616a; }
* { box-sizing:border-box; } body { margin:0; background:#edf2f3; color:var(--ink); font:15px/1.5 system-ui,sans-serif; }
main { background:white; max-width:1120px; margin:32px auto; padding:40px 48px; border-top:6px solid var(--accent); }
header { border-bottom:2px solid var(--ink); padding-bottom:20px; }
.customer { font-size:17px; font-weight:650; color:var(--accent); overflow-wrap:anywhere; }
h1 { margin:6px 0 4px; font-size:34px; line-height:1.14; letter-spacing:-.035em; }
h2 { font-size:21px; margin:22px 0 7px; overflow-wrap:anywhere; } p { margin:6px 0; }
.meta { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px 24px; padding:15px 0; margin:0; }
dt { font-weight:650; font-size:12px; color:var(--muted); } dd { margin:0; overflow-wrap:anywhere; }
.notice { padding:12px 14px; background:#f2f6f7; border-left:4px solid var(--accent); }
.summary { display:flex; flex-wrap:wrap; border-block:1px solid var(--line); margin:22px 0; }
.stat { padding:13px 24px 13px 0; margin-right:24px; } .stat strong { font-size:26px; display:block; line-height:1; font-variant-numeric:tabular-nums; }
.muted { color:var(--muted); font-size:13px; } .status { font-weight:700; white-space:nowrap; }
.match { color:#176446; } .mismatch { color:#9c3026; } .unknown { color:#76520d; }
table { width:100%; border-collapse:collapse; table-layout:fixed; margin-bottom:22px; font-size:13px; }
caption { text-align:left; color:var(--muted); margin-bottom:7px; }
th,td { padding:8px 9px; border-bottom:1px solid var(--line); vertical-align:top; text-align:left; overflow-wrap:anywhere; }
th { background:#e9eff0; font-size:12px; } th:nth-child(1){width:18%} th:nth-child(2){width:15%} th:nth-child(3){width:19%} th:nth-child(4){width:23%}
a { color:#125f67; text-underline-offset:2px; } footer { border-top:1px solid var(--line); padding-top:12px; color:var(--muted); font-size:12px; overflow-wrap:anywhere; }
@media(max-width:680px) { main { margin:0; padding:24px 16px; } h1 {font-size:27px;} .meta {grid-template-columns:1fr;} .stat {margin-right:8px;padding-right:12px;} table {font-size:12px;} th,td {padding:6px 3px;} .status {white-space:nowrap;} th:nth-child(1){width:19%} th:nth-child(2){width:20%} th:nth-child(3){width:19%} th:nth-child(4){width:20%} }
@media print { @page {size:letter landscape; margin:12mm;} body {background:white;font-size:11pt;} main {margin:0;padding:0;max-width:none;border-top:0;} h1 {font-size:24pt;} header {padding-bottom:10px;} .meta {padding:8px 0;gap:4px 24px;} .notice {padding:8px 12px;} .summary {margin:10px 0;} .stat {padding:8px 24px 8px 0;} h2 {break-after:avoid;margin:12px 0 4px;} thead {display:table-header-group;} tr {break-inside:avoid;} table {font-size:9pt;} th,td {padding:4px;} table {margin-bottom:10px;} .summary,.notice {break-inside:avoid;} section.file {break-before:auto;} footer {break-inside:avoid;} * { print-color-adjust:exact;} }
</style>
</head>
<body><main>
<header><div class="customer">{{ customer }}</div><h1>Video delivery preflight</h1><p class="muted">Metadata assessment · {{ generated }}</p></header>
<dl class="meta">
<div><dt>Player / firmware</dt><dd>{{ profile.player_model }} / {{ profile.firmware }}</dd></div>
<div><dt>Approved use case</dt><dd>{{ profile.use_case }}</dd></div>
<div><dt>Profile</dt><dd>{{ profile.id }} v{{ profile.version }} · {{ profile.approval }}</dd></div>
<div><dt>Metadata engine</dt><dd>MediaInfo {{ result.mediainfo_version }}</dd></div>
</dl>
<p class="notice"><strong>Playback verification: not performed.</strong> Metadata matches do not certify actual playback. Review mismatches and unknowns before delivery; verify on the approved player.</p>
<div class="summary" aria-label="Rule results">
<div class="stat"><strong>{{ result.files|length }}</strong> Files assessed</div>
<div class="stat match"><strong>{{ counts.match }}</strong> Match</div>
<div class="stat mismatch"><strong>{{ counts.mismatch }}</strong> Mismatch</div>
<div class="stat unknown"><strong>{{ counts.unknown }}</strong> Unknown</div>
</div>
{% for file in result.files %}
<section class="file"><h2>{{ file.file }}</h2>
<table><caption>Rule-by-rule metadata comparison</caption>
<thead><tr><th scope="col">Rule</th><th scope="col">Status</th><th scope="col">Observed</th><th scope="col">Expected</th><th scope="col">Reason / source</th></tr></thead>
<tbody>{% for finding in file.findings %}<tr><th scope="row">{{ finding.rule|replace('_',' ') }}</th><td class="status {{ finding.status }}">{{ finding.status|capitalize }}</td><td>{{ finding.observed|display }}</td><td>{{ finding.expected|display }}</td><td>{{ finding.reason }} · <a href="{{ finding.source }}">Rule source</a></td></tr>{% endfor %}</tbody>
</table></section>{% endfor %}
<footer>Profile SHA-256: {{ result.profile_sha256 }}<br>Generated with Digital Signage Video Preflight · Developed by Mad Mallard Solutions · MIT license.</footer>
</main></body></html>"""

def display(value):
    if value is None:
        return "Not available"
    if isinstance(value, str):
        return value
    if isinstance(value, dict) and "allowed" in value:
        return ", ".join(map(str, value["allowed"])) + (f" ± {value['tolerance_fps']} fps" if "tolerance_fps" in value else "")
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

def render_report(result, customer):
    env = Environment(autoescape=True, undefined=StrictUndefined)
    env.filters["display"] = display
    count = Counter(f["status"] for item in result["files"] for f in item["findings"])
    counts = {status: count[status] for status in ("match", "mismatch", "unknown")}
    return env.from_string(TEMPLATE).render(customer=customer, result=result, profile=result["profile"],
        counts=counts, generated=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
