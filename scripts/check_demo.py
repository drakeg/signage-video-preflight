"""Acceptance gate for synthetic files, all three outputs and per-rule counts."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
result = json.loads((out / "findings.json").read_text())
with (out / "findings.csv").open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
html = (out / "findings.html").read_text()
assert result["playback_verification"] == "not performed"
assert len(result["files"]) == 2 and len(rows) == 18
expected = {"match": 12, "mismatch": 3, "unknown": 3}
assert Counter(row["status"] for row in rows) == expected
assert Counter(f["status"] for item in result["files"] for f in item["findings"]) == expected
for status, count in expected.items():
    assert html.count(f">{status.capitalize()}</td>") == count
assert "Playback verification: not performed" in html
print("Verified 2 files, 18 findings, matching CSV/JSON/HTML classifications")
