package dev.meloda.yagodka.voice

import android.media.MediaRecorder
import android.os.Build
import java.io.File

/**
 * Records mono Ogg/Opus voice notes using the Android platform encoder.
 * Ogg/Opus capture is available from Android 10 (API 29).
 *
 * The CLEAN and STUDIO profiles select Android's voice-recognition audio
 * source, allowing the device's supported speech capture processing to apply.
 * Processing availability and strength remain device-dependent.
 */
class VoiceRecorder {

    private var recorder: MediaRecorder? = null
    private var outputFile: File? = null

    val isRecording: Boolean
        get() = recorder != null

    @Synchronized
    fun start(file: File, profile: VoiceRecordingProfile = VoiceRecordingProfile.CLEAN): File {
        check(recorder == null) { "A voice recording is already active." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            "Ogg/Opus voice recording requires Android 10 or newer."
        }

        file.parentFile?.mkdirs()
        if (file.exists()) file.delete()

        val activeRecorder = MediaRecorder()
        try {
            activeRecorder.setAudioSource(
                if (profile.noiseSuppression) MediaRecorder.AudioSource.VOICE_RECOGNITION
                else MediaRecorder.AudioSource.MIC
            )
            activeRecorder.setOutputFormat(MediaRecorder.OutputFormat.OGG)
            activeRecorder.setAudioEncoder(MediaRecorder.AudioEncoder.OPUS)
            activeRecorder.setAudioChannels(1)
            activeRecorder.setAudioSamplingRate(profile.sampleRateHz)
            activeRecorder.setAudioEncodingBitRate(profile.bitRateBps)
            activeRecorder.setOutputFile(file.absolutePath)
            activeRecorder.prepare()
            activeRecorder.start()

            recorder = activeRecorder
            outputFile = file
            return file
        } catch (error: Throwable) {
            runCatching { activeRecorder.reset() }
            runCatching { activeRecorder.release() }
            file.delete()
            throw error
        }
    }

    @Synchronized
    fun pause() {
        checkNotNull(recorder) { "No active voice recording." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            "Pause and resume require Android 7.0 or newer."
        }
        recorder?.pause()
    }

    @Synchronized
    fun resume() {
        checkNotNull(recorder) { "No active voice recording." }
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            "Pause and resume require Android 7.0 or newer."
        }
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
            throw IllegalStateException(
                "The voice recording is too short or could not be finalized.",
                error
            )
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
