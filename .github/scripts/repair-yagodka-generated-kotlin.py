#!/usr/bin/env python3
"""Repair deterministic Kotlin integration issues after all YAGODKA generators run."""
from pathlib import Path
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

discovery = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
patch(
    discovery,
    'val coverUrl = cover?.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }?.lastOrNull()',
    'val coverUrl = cover?.mapNotNull { image -> (image as? Map<*, *>)?.entries?.firstOrNull { it.key == "url" }?.value as? String }?.lastOrNull()',
    "Discovery cover URL extraction"
)

media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
patch(
    media,
    '            }\n            2 -> MediaUnavailable("Музыка",',
    '            }\n            }\n            2 -> MediaUnavailable("Музыка",',
    "Media Hub outer when branch closure"
)
