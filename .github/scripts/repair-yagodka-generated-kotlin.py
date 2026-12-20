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
# VK JSON objects use string keys. Normalize every star-projected object map
# before Kotlin compilation so expressions such as map["id"] have a valid key type.
discovery_source, star_map_count = re.subn(
    r"Map<\s*\*,\s*\*>",
    "Map<String, Any?>",
    discovery_source
)
print(f"Discovery object-map key types: normalized {star_map_count} star-projected map(s)")
# Kotlin forbids runtime checks against parameterized Map<String, Any?> because
# generic key/value types are erased. Keep runtime shape checks star-projected;
# only casts/typed declarations are normalized for string-key access.
discovery_source, erased_check_count = re.subn(
    r"\bis Map<String, Any\?>",
    "is Map<*, *>",
    discovery_source
)
print(f"Discovery map runtime checks: restored {erased_check_count} star-projected check(s)")
# Star-projected Map<*, *> has key type Nothing? in Kotlin; normalize every URL lookup.
# Kotlin star-projected maps cannot be indexed with a String key.
# Normalize both named map variables and lambda receivers such as `it`.
discovery_source, url_cast_count = re.subn(
    r'as\? Map<\*, \*>\)\?\.get\("url"\) as\? String',
    'as? Map<String, Any?>)?.get("url") as? String',
    discovery_source
)
if url_cast_count == 0 and 'Map<String, Any?>)?.get("url")' not in discovery_source:
    raise RuntimeError("YagodkaDiscoveryScreen.kt: URL map extraction anchors missing")
discovery_path.write_text(discovery_source, encoding="utf-8")
print(f"Discovery URL map extraction: normalized {url_cast_count} expression(s)")


media = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
source = media.read_text(encoding="utf-8")
if not re.search(r'(?m)^[ \t]*2 -> (?:MediaUnavailable\("Музыка",|YagodkaMusicCenterScreen\(\))', source):
    raise RuntimeError("YagodkaMediaHubScreen.kt: music tab branch anchor missing")
print("Media Hub music tab branch: verified; generated branch structure preserved")
