#!/usr/bin/env python3
"""Static guard for the complete YAGODKA VK voice-message pipeline."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

checks = {
    "app/src/main/AndroidManifest.xml": ["android.permission.RECORD_AUDIO"],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt": [
        "AudioRecord", "MediaCodec", "MUXER_OUTPUT_OGG", "SAMPLE_RATE = 16_000",
        "BIT_RATE = 16_000", "MAX_DURATION_MILLIS = 60_000L"
    ],
    "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt": [
        "uploadVoiceMessage", '"type" to "audio_message"', "audio/ogg", "voiceMessage?.toDomain()"
    ],
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt": [
        "VkAudioMessageDomain", 'append("audio_message")', 'this["attachment"]'
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt": [
        "onVoiceMessageRecorded(file: File)"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt": [
        "filesRepository.uploadVoiceMessage", "sendMessage(attachments = listOf(voiceMessage)"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt": [
        "YagodkaVoiceRecorder", "awaitLongPressOrCancellation", "readAmplitude()",
        "onVoiceMessageRecorded", "cancelDistancePx"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt": [
        "ExoPlayer", "MutableStateFlow", "PlaybackParameters", "fun toggle"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoskTranscriber.kt": [
        "ZipInputStream", "canonicalFile", "Recognizer", "MediaExtractor",
        "transcribeRemoteOgg", "deleteModel"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt": [
        "YagodkaVoicePlayer", "setSpeed", "YagodkaVoskTranscriber",
        "Офлайн-распознавание", "waveform"
    ],
    "feature/messageshistory/build.gradle.kts": ["libs.media3.exoplayer", "libs.vosk.android"],
    "gradle/libs.versions.toml": ['media3 = "1.11.1"', 'vosk = "0.3.47"']
}

errors = []
for relative, markers in checks.items():
    path = root / relative
    if not path.is_file():
        errors.append(f"Missing generated file: {relative}")
        continue
    content = path.read_text(encoding="utf-8")
    for marker in markers:
        if marker not in content:
            errors.append(f"{relative}: missing marker {marker!r}")

if errors:
    raise SystemExit("\n".join(errors))

print(f"VK voice pipeline static verification passed ({len(checks)} files).")
