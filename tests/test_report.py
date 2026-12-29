import csv
import json
import tempfile
import unittest
from pathlib import Path
from preflight.__main__ import main
from preflight.core import load_json, check, profile_digest
from preflight.templates import render_report

class ReportTests(unittest.TestCase):
    def test_escaped_report_and_all_rule_rows(self):
        p=load_json("profiles/fictional-player.json")
        result={"profile":p,"profile_sha256":profile_digest(p),"mediainfo_version":"25.04",
                "files":[{"file":"<script>bad</script>.mp4","findings":check(p,{})}]}
        html=render_report(result,"<img src=x onerror=alert(1)>")
        self.assertNotIn("<script>bad",html)
        self.assertNotIn("<img src=x",html)
        self.assertIn("&lt;script&gt;bad",html)
        self.assertIn("Playback verification: not performed",html)
        self.assertEqual(html.count(">Unknown</td>"),9)
        self.assertEqual(html.count(">Rule source</a>"),9)
    def test_cli_all_exports_and_fixture_counts(self):
        self.assertTrue(Path("fixtures/match.mp4").is_file(), "Generate synthetic fixtures first")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"report"
            self.assertEqual(main(["--profile","profiles/fictional-player.json","--output",str(out),
                                   "--input-dir","fixtures","--customer","AV Integrator"]),0)
            result=json.loads((out/"findings.json").read_text())
            html=(out/"findings.html").read_text()
            with (out/"findings.csv").open(encoding="utf-8-sig",newline="") as stream:
                rows=list(csv.DictReader(stream))
            self.assertEqual(len(rows),18)
            self.assertEqual(html.count(">Match</td>"),12)
            self.assertEqual(html.count(">Mismatch</td>"),3)
            self.assertEqual(html.count(">Unknown</td>"),3)
            self.assertEqual(len(result["files"]),2)
            self.assertIn("AV Integrator",html)
            self.assertEqual(main(["--profile","profiles/fictional-player.json","--output",str(out),
                                   "--input-dir","fixtures"]),2)
