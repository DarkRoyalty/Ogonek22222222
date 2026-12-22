#!/usr/bin/env python3
"""Static guard for the standalone YAGODKA voice recorder, playback and transcription components."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

checks = {
    "app/src/main/AndroidManifest.xml": ["android.permission.RECORD_AUDIO"],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt": [
        "AudioRecord", "MediaCodec", "MUXER_OUTPUT_OGG", "SAMPLE_RATE = 16_000",
        "BIT_RATE = 16_000", "MAX_DURATION_MILLIS = 60_000L", "fun elapsedMillis()", "fun readAmplitude()", "workerError"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt": [
        "ExoPlayer", "MutableStateFlow", "PlaybackParameters", "YagodkaAudioQueueItem", "fun playQueue", "fun seekBy", "fun stop", "fun removeQueueItem", "Player.REPEAT_MODE_ONE", "fun toggle"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoskTranscriber.kt": [
        "ZipInputStream", "canonicalFile", "Recognizer", "MediaExtractor",
        "transcribeRemoteOgg", "deleteModel"
    ],
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt": [
        "YagodkaVoicePlayer", "setSpeed", "YagodkaVoskTranscriber",
        "Офлайн-распознавание", "waveform", "seekBy(audioUrl, -10_000L)", "seekBy(audioUrl, 10_000L)", "stop(audioUrl)"
    ],
    "feature/messageshistory/build.gradle.kts": ["libs.media3.exoplayer", "libs.vosk.android"],
    "gradle/libs.versions.toml": ['media3 = "1.11.1"', 'vosk = "0.3.47"']
}

checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"] = [
    "uploadVoiceMessage(peerId, file)", "sendingVoiceFiles", "sentVoiceFiles",
    "preserveVoiceFileForRetry(file)", "onSuccess =", "onFailure =", "onComplete =",
    "attachments = listOf(voiceMessage)", "messagesUseCase.sendMessage(",
    "attachments = attachments", "voiceRandomIds", "stableRandomId",
    "randomId = stableRandomId", "randomId = randomId ?: Random.nextInt().toLong()",
    "voiceRandomIds.remove(randomKey)", "voice_file_consumed"
]
checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/model/MessagesHistoryArguments.kt"] = [
    "voiceFilePath: String? = null"
]
checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/navigation/MessagesHistoryNavigation.kt"] = [
    "navigateToMessagesHistory(convoId: Long, voiceFilePath: String?)",
    "MessagesHistoryArguments(convoId, voiceFilePath)"
]
checks["app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt"] = [
    "onSendToMessage", "navigate(peerId, file.absolutePath)"
]
checks["app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"] = [
    "onNavigateToMessagesHistory(intent.convoId, null)",
    "onNavigateToMessagesHistory = onNavigateToMessagesHistory"
]
checks["app/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt"] = [
    "onSendToMessage", "ConvoUseCase", "Отправить в сообщение", "ConvosFilter.ALL",
    "trimmedAudioExtension", "MUXER_OUTPUT_OGG", "audio/mp4a-latm", "MediaPlayer",
    "file.extension.equals(\"ogg\", ignoreCase = true)", "Фрагмент сохранён как OGG/Opus", "Фрагмент сохранён как M4A/AAC"
]

checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"] = [
    "detectTapGestures(", "onLongPress =", "tryAwaitRelease()", "voiceRecorder.start()",
    "voiceRecorder.stop()", "voiceRecorder.cancel()", "voiceRecorder.pause()", "voiceRecorder.resume()",
    "onVoiceMessageRecorded", "isVoicePaused", "amplitudeSamples.forEach",
    "Продолжить", "Пауза", "Отмена", "Отправить", "formatVoiceDuration(recordingElapsedMillis)"
]
checks["core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt"] = [
    "uploadVoiceMessage", "requireOggOpus(file)", "OpusHead", 'asRequestBody("audio/ogg".toMediaType())',
    "filesService.getUploadServer(", "filesService.upload(", "filesService.save(",
    "saved.voiceMessage?.toDomain()", "M4A/AAC"
]
checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt"] = [
    "fun pause()", "fun resume()", "pausedAtMillis", "totalPausedMillis", "elapsedMillis()"
]

checks["app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt"] = [
    "YagodkaVoicePlayer", "YagodkaAudioQueueItem", "playQueue", "OpenDocument",
    "takePersistableUriPermission", "addLocal", "content://", "seekBy",
    "10_000L", "stop(currentTrack.url)", "updateCurrentProgress"
]
checks["app/src/main/kotlin/dev/meloda/fast/yagodka/media/YagodkaMusicCenter.kt"] = [
    "YagodkaMusicQueueStore", "fun addLocal", "content", "http", "https"
]
checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt"] = [
    "ExoPlayer", "Player.STATE_ENDED", "created.release()", "fun toggle",
    "YagodkaAudioQueueItem", "fun playQueue", "fun seekBy", "fun stop",
    "fun removeQueueItem", "Player.REPEAT_MODE_ONE"
]
checks["feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"] = [
    "YagodkaVoicePlayer.release()"
]

service_source = (root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/messages/MessagesService.kt")
if service_source.is_file():
    service_text = service_source.read_text(encoding="utf-8")
    if 'store.getProducts' in service_text or "getPurchasedStickerPacks" in service_text:
        raise SystemExit("Voice/sticker task must not add store.getProducts or another sticker-pack VK method.")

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

# Voice Studio is part of the canonical :app module, not a standalone Gradle project.
studio_sources = [
    "OggOpusWriter.kt",
    "PcmAudioProcessor.kt",
    "VoiceConfigStore.kt",
    "VoiceRecorder.kt",
    "VoiceRecordingProfile.kt",
    "VoiceStudioPanel.kt",
    "VoiceStudioPreferences.kt",
]
studio_root = root / "app/src/main/kotlin/dev/meloda/yagodka/voice"
for name in studio_sources:
    source = studio_root / name
    if not source.is_file():
        errors.append(f"Missing integrated Voice Studio source: {source.relative_to(root)}")
    elif "package dev.meloda.yagodka.voice" not in source.read_text(encoding="utf-8")[:160]:
        errors.append(f"Invalid Voice Studio package declaration: {source.relative_to(root)}")

app_gradle = root / "app/build.gradle.kts"
if not app_gradle.is_file() or 'io.github.jaredmdobson:concentus:1.0.2' not in app_gradle.read_text(encoding="utf-8"):
    errors.append("Voice Studio Concentus dependency is missing from the canonical app module.")

voice_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt"
if not voice_screen.is_file() or "dev.meloda.yagodka.voice.VoiceStudioPanel" not in voice_screen.read_text(encoding="utf-8"):
    errors.append("Media Hub Voice Studio screen is not connected to the integrated app source.")

music_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt"
if music_screen.is_file() and "MediaPlayer" in music_screen.read_text(encoding="utf-8"):
    errors.append("Music Center must use the shared ExoPlayer facade, not MediaPlayer.")

voice_player = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt"
if voice_player.is_file():
    player_text = voice_player.read_text(encoding="utf-8")
    if "ExoPlayer.Builder" not in player_text or "fun playQueue" not in player_text:
        errors.append("Voice and Music must share the same ExoPlayer implementation.")

if errors:
    raise SystemExit("\n".join(errors))

print(f"Shared YAGODKA audio core and unchanged VK voice pipeline verified ({len(checks)} files).")
