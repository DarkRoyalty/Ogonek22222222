#!/usr/bin/env python3
"""Verify the Media Hub uses the canonical YAGODKA component layer without duplicate hero panels."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

required = (
    "import dev.meloda.fast.ui.components.YagodkaPanel",
    "YagodkaPanel(",
    "Фото · ${photos.size}",
    "Видео · ${videos.size}",
)
missing = [item for item in required if item not in source]
if "медиатек" not in source.lower():
    missing.append("a visible media-library title")
if missing:
    raise RuntimeError(f"{relative}: canonical Media Hub panel is incomplete: {missing}")

if source.lower().count("медиатек") != 1 or source.count("YagodkaPanel(") < 3:
    raise RuntimeError(f"{relative}: expected shared hero, empty-state and unavailable-state panels")

if "↻  Обновить" not in source or "refreshKey" not in source:
    raise RuntimeError(f"{relative}: Media Hub refresh control is missing")

print("YAGODKA NEXT Media Hub verified: canonical hero, refresh action, live VK photo/video counts and branded empty states.")
