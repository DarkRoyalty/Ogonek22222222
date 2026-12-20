#!/usr/bin/env python3
"""Install the native Opus/OGG recorder foundation for YAGODKA NEXT voice messages."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

source = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt"
source.parent.mkdir(parents=True, exist_ok=True)
source.write_text(r'''package dev.meloda.fast.messageshistory.voice

import android.media.MediaRecorder
import android.os.Build
import android.content.Context
import java.io.File
import java.util.UUID

/**
 * Records a mono Opus stream in an OGG container for VK audio_message uploads.
 *
 * Android exposes the OGG/Opus MediaRecorder profile from API 29. We fail
 * explicitly on older releases rather than silently creating an incompatible
 * AAC/MP4 file and presenting it as a VK voice message.
 */
class YagodkaVoiceRecorder(context: Context) {

    private val appContext = context.applicationContext
    private var recorder: MediaRecorder? = null
    private var outputFile: File? = null
    private var startedAtMillis: Long = 0L

    val isRecording: Boolean
        get() = recorder != null

    fun start(): File {
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            "Запись голосовых сообщений в формате Opus требует Android 10 или новее."
        }
        check(recorder == null) { "Запись уже выполняется." }

        val directory = File(appContext.cacheDir, "yagodka-voice").apply {
            if (!exists() && !mkdirs()) error("Не удалось создать папку для голосового сообщения.")
        }
        val file = File(directory, "voice-${UUID.randomUUID()}.ogg")
        val mediaRecorder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            MediaRecorder(appContext)
        } else {
            @Suppress("DEPRECATION")
            MediaRecorder()
        }

        try {
            mediaRecorder.apply {
                setAudioSource(MediaRecorder.AudioSource.MIC)
                setOutputFormat(MediaRecorder.OutputFormat.OGG)
                setAudioEncoder(MediaRecorder.AudioEncoder.OPUS)
                setAudioChannels(1)
                setAudioSamplingRate(24_000)
                setAudioEncodingBitRate(24_000)
                setMaxDuration(MAX_DURATION_MILLIS)
                setMaxFileSize(MAX_FILE_BYTES)
                setOutputFile(file.absolutePath)
                setOnInfoListener { active, what, _ ->
                    if (what == MediaRecorder.MEDIA_RECORDER_INFO_MAX_DURATION_REACHED ||
                        what == MediaRecorder.MEDIA_RECORDER_INFO_MAX_FILESIZE_REACHED
                    ) {
                        runCatching { active.stop() }
                    }
                }
                prepare()
                start()
            }
            recorder = mediaRecorder
            outputFile = file
            startedAtMillis = System.currentTimeMillis()
            return file
        } catch (error: Throwable) {
            runCatching { mediaRecorder.reset() }
            runCatching { mediaRecorder.release() }
            file.delete()
            throw error
        }
    }

    /**
     * Stops recording and returns a validated OGG file, or null if it is empty.
     * The caller owns the returned cache file and should delete it after upload.
     */
    fun stop(): File? {
        val active = recorder ?: return null
        val file = outputFile
        recorder = null
        outputFile = null

        val duration = System.currentTimeMillis() - startedAtMillis
        startedAtMillis = 0L
        val stopped = runCatching { active.stop() }.isSuccess
        runCatching { active.reset() }
        runCatching { active.release() }

        if (!stopped || duration < MIN_DURATION_MILLIS || file == null ||
            !file.isFile || file.length() <= 0L || file.length() > MAX_FILE_BYTES
        ) {
            file?.delete()
            return null
        }
        return file
    }

    fun cancel() {
        val active = recorder
        val file = outputFile
        recorder = null
        outputFile = null
        startedAtMillis = 0L
        if (active != null) {
            runCatching { active.stop() }
            runCatching { active.reset() }
            runCatching { active.release() }
        }
        file?.delete()
    }

    companion object {
        const val MAX_DURATION_MILLIS = 180_000
        const val MAX_FILE_BYTES = 5L * 1024L * 1024L
        const val MIN_DURATION_MILLIS = 500L
    }
}
''', encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
text = manifest.read_text(encoding="utf-8")
permission = '    <uses-permission android:name="android.permission.RECORD_AUDIO" />'
if permission not in text:
    anchor = '    <uses-permission android:name="android.permission.INTERNET" />'
    if text.count(anchor) != 1:
        raise RuntimeError("Manifest INTERNET permission anchor missing or ambiguous")
    text = text.replace(anchor, anchor + "\n" + permission, 1)
    manifest.write_text(text, encoding="utf-8")

print("Installed the Opus/OGG voice recorder foundation and RECORD_AUDIO permission.")
