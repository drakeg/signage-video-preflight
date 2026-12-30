from pathlib import Path
readme = Path("README.md").read_text()
section = readme.split("## Local CLI",1)[0]
for text in ("actions/workflows/ci.yml/badge.svg", "github/license/drakeg/", "github/v/release/drakeg/", "github/issues/drakeg/", "github/issues-pr/drakeg/", "MediaInfo-25.04"):
    assert text in section, f"Missing badge: {text}"
assert Path(".github/workflows/ci.yml").is_file()
assert Path("LICENSE").is_file()
