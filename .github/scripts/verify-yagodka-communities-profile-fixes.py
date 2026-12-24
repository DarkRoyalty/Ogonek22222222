#!/usr/bin/env python3
"""Verify canonical communities/friends/profile destinations without fake data."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing YAGODKA source: {path}")
    return target.read_text(encoding="utf-8")

main = read("app/src/main/java/com/vknofeelings/app/MainActivity.kt")
screens = read("app/src/main/java/com/vknofeelings/app/ui/YagodkaScreens.kt")
native = read("app/src/main/java/com/vknofeelings/app/ui/YagodkaNativeScreens.kt")
for token in ("YagodkaPage.COMMUNITIES ->", 'initialUrl = "https://vk.com/groups"', "YagodkaPage.FRIENDS ->", 'initialUrl = "https://vk.com/friends"'):
    if token not in main:
        raise SystemExit("Communities/friends route missing: " + token)
for token in ("fun YagodkaCommunitiesScreen(", "fun YagodkaProfileScreen("):
    if token not in screens:
        raise SystemExit("Canonical screen function missing: " + token)
for token in ("fun YagodkaNativeProfileScreen(", "YagodkaPage.FULL_PROFILE", "YagodkaPage.FRIENDS"):
    if token not in native:
        raise SystemExit("Profile identity/navigation missing: " + token)
for source_name, source in (("MainActivity", main), ("YagodkaScreens", screens), ("YagodkaNativeScreens", native)):
    if "unreadCount =" in source and "badge" in source.lower():
        raise SystemExit(f"{source_name}: do not display fabricated unread community badges")
print("Communities, friends and profile destinations are wired to their current in-app routes.")
