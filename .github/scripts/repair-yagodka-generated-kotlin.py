#!/usr/bin/env python3
"""Repair deterministic Kotlin integration issues after all YAGODKA generators run."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count == 0:
        if new in source:
            print(f"{label}: already applied")
            return
        raise RuntimeError(f"{relative}: missing repair anchor for {label}")
    if count != 1:
        raise RuntimeError(f"{relative}: ambiguous repair anchor for {label}: {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    print(f"{label}: repaired")

main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_path = root / main
main_source = main_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.graphics.Color" not in main_source:
    anchor = "package dev.meloda.fast.presentation\n"
    if main_source.count(anchor) != 1:
        raise RuntimeError("MainScreen.kt: package anchor missing")
    main_path.write_text(main_source.replace(anchor, anchor + "\nimport androidx.compose.ui.graphics.Color\n", 1), encoding="utf-8")
    print("MainScreen Color import: repaired")
else:
    print("MainScreen Color import: already present")

discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
patch(
    discovery,
    'val coverUrl = cover?.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }?.lastOrNull()',
    'val coverUrl = cover?.mapNotNull { image -> (image as? Map<*, *>)?.entries?.firstOrNull { it.key == "url" }?.value as? String }?.lastOrNull()',
    "Discovery cover URL extraction"
)

media = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
source = media.read_text(encoding="utf-8")
# The music generator replaces the original unavailable placeholder with the local Music Center.
match = re.search(
    r'(?m)^([ \\t]*)2 -> (?:MediaUnavailable\\("Музыка",|YagodkaMusicCenterScreen\\(\\))',
    source
)
if not match:
    raise RuntimeError("YagodkaMediaHubScreen.kt: music tab branch anchor missing")
indent = match.group(1)
prefix_lines = source[:match.start()].splitlines()
closing_count = 0
for line in reversed(prefix_lines):
    if line.strip() == "}" and len(line) - len(line.lstrip(" \\t")) == len(indent):
        closing_count += 1
    else:
        break
if closing_count >= 2:
    print("Media Hub outer when branch closure: already present")
elif closing_count == 1:
    source = source[:match.start()] + indent + "}\\n" + source[match.start():]
    media.write_text(source, encoding="utf-8")
    print("Media Hub outer when branch closure: repaired")
else:
    raise RuntimeError("YagodkaMediaHubScreen.kt: expected inner when closure before music tab")
