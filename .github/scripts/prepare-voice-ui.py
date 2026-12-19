#!/usr/bin/env python3
"""Keep Voice Studio standalone until the VK voice-upload pipeline exists.

The conversation composer must not expose a send action that cannot upload an
audio file through VK's messages upload API. Voice recording, preview, trim,
and export remain available in the dedicated Voice Studio screen.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
composer = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"

if not composer.is_file():
    raise SystemExit(f"Conversation composer source not found: {composer}")

print("Voice Studio remains available as a standalone tool; VK voice upload is not yet implemented.")
