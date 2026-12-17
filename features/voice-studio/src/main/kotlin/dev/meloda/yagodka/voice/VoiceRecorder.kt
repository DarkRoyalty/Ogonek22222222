package dev.meloda.yagodka.voice

import android.media.MediaRecorder
import android.os.Build
import dev.meloda.fast.datastore.AppSettings
import java.io.File

/**
 * Records mono Ogg/Opus voice notes and optionally attaches Android's
 * audio capture using Android MediaRecorder.
 */
class VoiceRecorder {
    private var recorder: MediaRecorder? = null
    private var outputFile: File? = null

    val isRecording: Boolean
        get() = recorder != null

    val maxAmplitude: Int
        get() = runCatching { recorder?.maxAmplitude ?: 0 }.getOrDefault(0)

    @Synchronized
    fun start(
        file: File,
        profile: VoiceRecordingProfile = VoiceRecordingProfile.fromId(AppSettings.Voice.profileId)
    ): File {
        check(recorder == null) { "A voice recording is already active." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            "Ogg/Opus voice recording requires Android 10 or newer."
        }
        file.parentFile?.mkdirs()
        if (file.exists()) file.delete()

        val activeRecorder = MediaRecorder()
        try {
            activeRecorder.setAudioSource(
                if (profile.usesSpeechAudioSource) MediaRecorder.AudioSource.VOICE_RECOGNITION
                else MediaRecorder.AudioSource.MIC
            )
            activeRecorder.setOutputFormat(MediaRecorder.OutputFormat.OGG)
            activeRecorder.setAudioEncoder(MediaRecorder.AudioEncoder.OPUS)
            activeRecorder.setAudioChannels(1)
            activeRecorder.setAudioSamplingRate(profile.sampleRateHz)
            activeRecorder.setAudioEncodingBitRate(AppSettings.Voice.bitrateKbps * 1_000)
            activeRecorder.setOutputFile(file.absolutePath)
            activeRecorder.prepare()
            activeRecorder.start()

            recorder = activeRecorder
            outputFile = file
            return file
        } catch (error: Throwable) {
            runCatching { activeRecorder.reset() }
            runCatching { activeRecorder.release() }
            recorder = null
            outputFile = null
            file.delete()
            throw error
        }
    }

    @Synchronized
    fun pause() {
        checkNotNull(recorder) { "No active voice recording." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.N)
        recorder?.pause()
    }

    @Synchronized
    fun resume() {
        checkNotNull(recorder) { "No active voice recording." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.N)
        recorder?.resume()
    }

    @Synchronized
    fun stop(): File {
        val activeRecorder = checkNotNull(recorder) { "No active voice recording." }
        val file = checkNotNull(outputFile)
        recorder = null
        outputFile = null
        return try {
            activeRecorder.stop()
            file
        } catch (error: RuntimeException) {
            file.delete()
            throw IllegalStateException("Recording could not be finalized.", error)
        } finally {
            runCatching { activeRecorder.reset() }
            runCatching { activeRecorder.release() }
        }
    }

    @Synchronized
    fun cancel() {
        val activeRecorder = recorder
        val file = outputFile
        recorder = null
        outputFile = null
        if (activeRecorder != null) {
            runCatching { activeRecorder.stop() }
            runCatching { activeRecorder.reset() }
            runCatching { activeRecorder.release() }
        }
        file?.delete()
    }
}
