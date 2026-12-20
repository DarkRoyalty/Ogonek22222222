#!/usr/bin/env python3
"""Keep Voice Studio in the dedicated Media Hub instead of duplicating it in Systems."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
source = screen.read_text(encoding="utf-8")

# Voice Studio is registered as the final tab of YagodkaMediaHubScreen by
# prepare-yagodka-strict-ui.py. Systems remains focused on backup, privacy,
# organizer, favorites and QR utilities.
if "VoiceStudioPanel" in source:
    raise RuntimeError("Voice Studio must not be duplicated in the Systems Hub")

print("Voice Studio reserved for the dedicated Media Hub tab.")
