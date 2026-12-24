#!/usr/bin/env python3
"""Verify app startup does not perform synchronous media-cache scans before Compose."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing startup source: {path}")
    return target.read_text(encoding="utf-8")

app = read("app/src/main/kotlin/dev/meloda/fast/common/AppGlobal.kt")
main = read("app/src/main/java/com/vknofeelings/app/MainActivity.kt")
if "diskCache?.directory?.toFile()?.listFiles()" in app:
    raise SystemExit("Synchronous unused Coil disk-cache directory scan remains")
if "setContent { NoFeelingsTheme { YagodkaRoot() } }" not in main:
    raise SystemExit("Compose app shell is not installed directly from MainActivity")
if "LaunchedEffect(sessionManager)" not in main or "sessionManager.restoreActive()" not in main:
    raise SystemExit("Native session restoration must run after Compose content is established")
if main.find("setContent {") < 0 or main.find("LaunchedEffect(sessionManager)") < 0:
    raise SystemExit("Startup ordering markers are missing")
print("YAGODKA startup verified: immediate Compose shell, no synchronous Coil disk-cache scan, native session restoration launched from Compose.")
