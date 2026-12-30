# Sprints
## Sprint 1 — Metadata rule engine (merged PR #1; CI passed)
- [x] Strict schema v1 validation, per-rule HTTPS sources, profile ID/version/digest and player/firmware/use-case declaration.
- [x] MediaInfo JSON extraction and conservative match/mismatch/unknown for all nine rules; no playback claims.
- [x] CLI JSON/CSV; spreadsheet formula protection; no overwrite of report directory.
- [x] Synthetic color/silence MP4 generation; exact all-match fixture and mixed mismatch/unknown fixture.
- [x] Invalid, missing and ambiguous metadata tests.
- [x] Local test: Python 3.12.16, MediaInfo 25.04, FFmpeg 7.1.6; 10 tests passed in 0.148s (wall 0.223s), generation 0.485s. No customer media.
- [x] Remote CI and PR review.
## Sprint 2 — Pilot deliverables (in progress, PR #2)
- [x] Jinja 3.1.6 and MarkupSafe pinned; verify dependency notices; branded printable local HTML, autoescape and no remote assets; keep developer credit footer only.
- [x] One-shot Compose demo with pinned MediaInfo, read-only media/profile, writable new output, no network at runtime, non-root; record clean install.
- [x] Visually review actual screen and print output and compare every displayed rule with fixture metadata; record runtimes/commands.
- [ ] Refine and review the existing $175 pilot hypothesis (no outreach).
- [x] Sprint 2 regression suite: 12 tests passed locally using Python 3.13.5, Jinja 3.1.6, MarkupSafe 2.1.5 and MediaInfo 25.04; all 18 rule findings cross-checked across JSON, CSV and HTML. Fixed fixture regression that previously caused the real fixture test to skip.
- [x] CI adds mandatory Compose smoke and actual report assertions; remote checks pending.

- [x] MacBook Pro ARM64 clean build/run 19.927s; warm retest 1.299s; all 18 findings agree; original SHA256 unchanged. Chrome device emulation at 390/768/1440 showed 18 rows and no viewport overflow; inspected both landscape PDF print pages. Adjusted narrow-screen and print layouts and retested.
- [ ] Final independent review, remote CI, real approved profile and full image vulnerability review before customer use. No actual player playback performed.
