#!/usr/bin/env python3
"""Verify bundled typography assets without network access.

The upstream UI module already vendors Google Sans and Roboto. Keep CI
reproducible and avoid downloading fonts from rate-limited external hosts.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
font_dir = root / "core/ui/src/main/res/font"
required = (
    "google_sans_regular.ttf",
    "google_sans_medium.ttf",
    "google_sans_bold.ttf",
    "roboto_regular.ttf",
    "roboto_medium.ttf",
    "roboto_bold.ttf",
)
missing = [name for name in required if not (font_dir / name).is_file()]
if missing:
    raise SystemExit("Missing bundled typography assets: " + ", ".join(missing))

# Validate the TTF headers so a truncated or placeholder asset cannot pass.
for name in required:
    path = font_dir / name
    with path.open("rb") as stream:
        header = stream.read(4)
    if header not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
        raise SystemExit(f"Invalid bundled font file: {path}")

print("Bundled Google Sans and Roboto font assets verified; no network download required.")
