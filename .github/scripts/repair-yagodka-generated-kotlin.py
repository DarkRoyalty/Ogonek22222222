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
discovery_path = root / discovery
discovery_source = discovery_path.read_text(encoding="utf-8")
# Keep heterogeneous VK JSON maps star-projected. The discovery generator
# provides a string-key accessor extension, avoiding erased generic checks
# and invalid indexing against Map<*, *>.
if "private operator fun Map<*, *>.get(key: String): Any?" not in discovery_source:
    raise RuntimeError("YagodkaDiscoveryScreen.kt: safe VK map accessor is missing")
discovery_path.write_text(discovery_source, encoding="utf-8")
print("Discovery VK JSON map accessor: verified; heterogeneous map types preserved")


media = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
source = media.read_text(encoding="utf-8")
if not re.search(r'(?m)^[ \t]*2 -> (?:MediaUnavailable\("Музыка",|YagodkaMusicCenterScreen\(\))', source):
    raise RuntimeError("YagodkaMediaHubScreen.kt: music tab branch anchor missing")
print("Media Hub music tab branch: verified; generated branch structure preserved")
