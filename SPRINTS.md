# Sprints
## Sprint 1 — Metadata rule engine (implemented; PR/CI review pending)
- [x] Strict schema v1 validation, per-rule HTTPS sources, profile ID/version/digest and player/firmware/use-case declaration.
- [x] MediaInfo JSON extraction and conservative match/mismatch/unknown for all nine rules; no playback claims.
- [x] CLI JSON/CSV; spreadsheet formula protection; no overwrite of report directory.
- [x] Synthetic color/silence MP4 generation; exact all-match fixture and mixed mismatch/unknown fixture.
- [x] Invalid, missing and ambiguous metadata tests.
- [x] Local test: Python 3.12.16, MediaInfo 25.04, FFmpeg 7.1.6; 10 tests passed in 0.148s (wall 0.223s), generation 0.485s. No customer media.
- [ ] Remote CI and PR review.
## Sprint 2 — Pilot deliverables (next, Paperclip)
- [ ] Jinja 3.1.6 and MarkupSafe pinned; verify dependency notices; branded printable local HTML, autoescape and no remote assets; keep developer credit footer only.
- [ ] One-shot Compose demo with pinned MediaInfo, read-only media/profile, writable new output, no network at runtime, non-root; record clean install.
- [ ] Visually review actual screen and print output and compare every displayed rule with fixture metadata; record runtimes/commands.
- [ ] Refine and review the existing $175 pilot hypothesis (no outreach).
