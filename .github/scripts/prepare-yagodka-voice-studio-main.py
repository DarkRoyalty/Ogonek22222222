#!/usr/bin/env python3
"""Validate the isolated Voice Studio library; never inject it into a standalone VK client."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
source_root = root / "mod/voice-studio/src/main/java/dev/meloda/yagodka/voice"
required = {
    "VoiceStudioPanel.kt",
    "VoiceRecorder.kt",
    "VoiceConfigStore.kt",
    "VoiceRecordingProfile.kt",
    "VoiceStudioPreferences.kt",
    "PcmAudioProcessor.kt",
    "OggOpusWriter.kt",
    "VoiceStudioConversation.kt",
}
present = {path.name for path in source_root.glob("*.kt")}
missing = sorted(required - present)
if missing:
    raise SystemExit(f"Isolated Voice Studio library is incomplete: {missing}")

for path in source_root.glob("*.kt"):
    content = path.read_text(encoding="utf-8")
    if not content.startswith("package dev.meloda.yagodka.voice"):
        raise SystemExit(f"Unexpected package declaration in {path.name}")
    forbidden = ("dev.meloda.fast.", "ConvoUseCase", "VkConvo", "koinInject")
    found = [marker for marker in forbidden if marker in content]
    if found:
        raise SystemExit(f"{path.name} still depends on host/client internals: {found}")

print("Host-independent Voice Studio library source set verified; no app injection or Fast Messenger auth/data dependency.")
