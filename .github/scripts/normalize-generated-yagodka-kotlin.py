#!/usr/bin/env python3
"""Normalize escaped import separators after all generated Kotlin patches."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
targets = (
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
)
for relative in targets:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    normalized = source.replace("\\nimport ", "\nimport ")
    if normalized != source:
        path.write_text(normalized, encoding="utf-8")
        print(f"{relative}: normalized escaped import separators")
    else:
        print(f"{relative}: import separators already valid")
