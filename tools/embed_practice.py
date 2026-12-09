#!/usr/bin/env python3
"""Rebuild practice/ into a ZIP and embed it into both download links."""
import base64
import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "practice"
HTML = ROOT / "index.html"

SKIP_DIRS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".git", ".venv", "build", "dist", "data", "output"}
SKIP_NAMES = {".DS_Store"}


def practice_files():
    for path in sorted(SOURCE.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(SOURCE)
        if any(part in SKIP_DIRS or part.endswith(".egg-info") for part in rel.parts):
            continue
        if path.name in SKIP_NAMES or path.suffix == ".pyc":
            continue
        yield path, rel.as_posix()


def main():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, arcname in practice_files():
            archive.write(path, arcname)

    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    html = HTML.read_text(encoding="utf-8")
    html, count = re.subn(
        r"data:application/zip;base64,[A-Za-z0-9+/=]+",
        "data:application/zip;base64," + b64,
        html,
    )
    if count != 2:
        raise SystemExit(f"Expected 2 download links, found {count}")
    HTML.write_text(html, encoding="utf-8")
    print(f"Embedded {len(b64)} base64 chars into {count} links")


if __name__ == "__main__":
    main()
