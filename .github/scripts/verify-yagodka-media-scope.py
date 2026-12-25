#!/usr/bin/env python3
"""Verify VK Video and music remain available while VK Clips stay out of YAGODKA."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
media = root / "vendor/fast-messenger/app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
source = media.read_text(encoding="utf-8")

required = (
    'listOf("Фото", "Видео", "Музыка"',
    "service.getMyVideos(",
    "fun loadMoreVideos()",
    "service.getMyPhotos(",
    "2 -> YagodkaMusicCenterScreen()",
    "YagodkaMusicQueueStore",
)
for marker in required:
    if marker not in source:
        raise SystemExit(f"Media scope regression: required VK media feature missing: {marker}")

music_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt"
if not music_screen.is_file() or "fun YagodkaMusicCenterScreen()" not in music_screen.read_text(encoding="utf-8"):
    raise SystemExit("Media scope regression: dedicated YAGODKA Music Center screen is missing.")

tab_match = re.search(r'listOf\(([^\n]*?)\)\.forEachIndexed', source)
if tab_match:
    tab_declaration = tab_match.group(1)
    if re.search(r'"Клипы(?: VK)?"', tab_declaration, flags=re.IGNORECASE):
        raise SystemExit("VK Clips must not appear as a Media Hub tab.")
else:
    raise SystemExit("Could not verify the Media Hub tab declaration.")

if "getMyVideos(" not in source:
    raise SystemExit("VK Video API request was removed unexpectedly.")

print("Media scope OK: VK Video catalog + pagination and Music Center remain; VK Clips tab is absent.")
