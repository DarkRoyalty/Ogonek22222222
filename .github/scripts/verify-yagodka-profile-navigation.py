#!/usr/bin/env python3
"""Verify the canonical YAGODKA profile routes and avoid fake VK Video entries."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing profile source: {path}")
    return target.read_text(encoding="utf-8")

profile = read("app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt")
main = read("app/src/main/java/com/vknofeelings/app/MainActivity.kt")
for token in ("fun YagodkaNativeProfileScreen(", "UserConfig.userId", "YagodkaPage.FULL_PROFILE", "YagodkaPage.FRIENDS", "NativeAuthRequired"):
    if token not in profile:
        raise SystemExit("Profile screen missing route/state marker: " + token)
for token in ("YagodkaPage.PROFILE ->", "YagodkaPage.FULL_PROFILE ->", "YagodkaPage.FRIENDS ->", 'initialUrl = "https://vk.com/id0"', 'initialUrl = "https://vk.com/friends"'):
    if token not in main:
        raise SystemExit("Main navigation missing profile route: " + token)
if "VK Видео" in profile or "YagodkaPage.VIDEO" in profile:
    raise SystemExit("Profile screen must not add an Akane/VK Video menu item")
print("YAGODKA profile identity, own-profile route, friends route and full-profile WebView verified.")
