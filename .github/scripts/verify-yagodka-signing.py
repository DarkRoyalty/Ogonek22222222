#!/usr/bin/env python3
"""Verify both Android build types are wired to the one app signing config."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")

required = (
    'create("app")',
    'storeFile = file(keystorePath)',
    'System.getenv("ANDROID_KEYSTORE_PASSWORD")',
    'System.getenv("ANDROID_KEY_ALIAS")',
    'System.getenv("ANDROID_KEY_PASSWORD")',
    'named("debug") {',
    'named("release") {',
)
for marker in required:
    if marker not in gradle:
        raise SystemExit(f"Unified signing configuration missing: {marker}")

debug_block = gradle.split('named("debug") {', 1)[1].split("\n        }", 1)[0]
release_block = gradle.split('named("release") {', 1)[1].split("\n        }", 1)[0]
expected = 'signingConfig = signingConfigs.getByName("app")'
if expected not in debug_block:
    raise SystemExit("Debug does not use the app signing config.")
if expected not in release_block:
    raise SystemExit("Release does not use the app signing config.")
if 'signingConfig = signingConfigs.getByName("debug")' in gradle:
    raise SystemExit("Automatic Android debug signing is forbidden.")

if 'applicationId = "com.vknofeelings.app"' not in gradle:
    raise SystemExit("Unexpected applicationId: update installs require the established package id.")
if 'applicationIdSuffix = ".debug"' not in gradle:
    raise SystemExit("Debug package suffix must remain .debug to preserve updates from the previously distributed Debug APK.")
release_block = gradle.split('named("release") {', 1)[1].split("\n        }", 1)[0]
if "applicationIdSuffix" in release_block:
    raise SystemExit("Release package id must remain the base applicationId.")
import re
version_match = re.search(r"versionCode\s*=\s*(\d+)", gradle)
if not version_match or int(version_match.group(1)) < 12:
    raise SystemExit("versionCode must be at least 12 so this build updates the previous YAGODKA version.")
print("Unified app signing verified: Debug and Release both use signingConfigs.app.")
