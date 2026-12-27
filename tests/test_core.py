import copy
import json
import tempfile
import unittest
from pathlib import Path
from preflight.core import check, validate_profile, load_json, scan, mediainfo_version
from preflight.__main__ import safe_cell, main

PROFILE = load_json("profiles/fictional-player.json")
TRACKS = [{"@type":"General","Format":"MPEG-4"},
          {"@type":"Video","Format":"AVC","Width":"1920","Height":"1080","FrameRate":"30.000","FrameRate_Mode":"CFR"},
          {"@type":"Audio","Format":"AAC","Channels":"2","SamplingRate":"48000"}]

def statuses(tracks):
    return {r["rule"]:r["status"] for r in check(PROFILE, {"media":{"track":tracks}})}

class CoreTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(set(statuses(TRACKS).values()), {"match"})
    def test_mismatch(self):
        t = copy.deepcopy(TRACKS)
        t[1]["Width"] = "1280"
        self.assertEqual(statuses(t)["width"], "mismatch")
    def test_missing_audio(self):
        self.assertEqual(statuses(TRACKS[:2])["audio_codec"], "unknown")
    def test_multiple_streams(self):
        self.assertEqual(statuses(TRACKS+[TRACKS[1]])["width"], "unknown")
    def test_ambiguous(self):
        t = copy.deepcopy(TRACKS)
        t[1]["Width"] = "1920 / 1280"
        t[1]["FrameRate_Mode"] = "VFR"
        self.assertEqual(statuses(t)["width"], "unknown")
        self.assertEqual(statuses(t)["frame_rate"], "unknown")
    def test_bad_metadata(self):
        for data in ({}, {"media": {"track": [None]}}, {"media": None}):
            self.assertEqual({f["status"] for f in check(PROFILE, data)}, {"unknown"})
    def test_profile(self):
        self.assertEqual(validate_profile(PROFILE), PROFILE)
        for change in ("missing", "bool", "bad_source", "duplicate", "negative", "nan"):
            p=copy.deepcopy(PROFILE)
            if change=="missing": del p["rules"]["width"]
            elif change=="bool": p["rules"]["width"]["allowed"]=[True]
            elif change=="bad_source": p["rules"]["width"]["source"]="http://example.com"
            elif change=="duplicate": p["rules"]["width"]["allowed"]=[1920,1920]
            elif change=="negative": p["rules"]["width"]["allowed"]=[-1]
            else: p["rules"]["frame_rate"]["tolerance"]=float("nan")
            with self.subTest(change=change), self.assertRaises(ValueError): validate_profile(p)
    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"profile.json"; f.write_text('{"id":1,"id":2}')
            with self.assertRaises(ValueError): load_json(f)
    def test_csv_formula(self):
        for s in ("=1+1", "+cmd", "-1", "@SUM(1)", "  =1", "\ttext"):
            self.assertTrue(safe_cell(s).startswith("'"))
    def test_real_fixtures(self):
        if not Path("fixtures/match.mp4").exists():
            self.skipTest("Generate fixtures with scripts/fixtures.sh first")
        self.assertEqual(mediainfo_version(), "25.04")
        a=scan(Path("fixtures/match.mp4"), PROFILE)
        b=scan(Path("fixtures/mismatch-no-audio.mp4"), PROFILE)
        self.assertEqual({f["status"] for f in a["findings"]}, {"match"})
        self.assertEqual({f["status"] for f in b["findings"]}, {"match","mismatch","unknown"})
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"out"
            self.assertEqual(main(["--profile","profiles/fictional-player.json","--output",str(p),"fixtures/match.mp4","fixtures/mismatch-no-audio.mp4"]),0)
            report=json.loads((p/"findings.json").read_text())
            self.assertEqual(len(report["files"]),2)
            self.assertEqual(report["playback_verification"],"not performed")
            self.assertEqual(main(["--profile","profiles/fictional-player.json","--output",str(p),"fixtures/match.mp4"]),2)
