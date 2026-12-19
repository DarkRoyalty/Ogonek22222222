package dev.meloda.yagodka.voice

import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.media.audiofx.AcousticEchoCanceler
import android.media.audiofx.AutomaticGainControl
import android.media.audiofx.NoiseSuppressor
import dev.meloda.fast.datastore.AppSettings
import io.github.jaredmdobson.concentus.OpusApplication
import io.github.jaredmdobson.concentus.OpusEncoder
import io.github.jaredmdobson.concentus.OpusSignal
import java.io.File
import kotlin.math.ceil

/**
 * Real-time voice-note pipeline:
 * AudioRecord -> Android capture effects -> PCM speech DSP -> Concentus Opus -> Ogg.
 *
 * All capture and encoding work runs on a dedicated thread. The encoder and
 * Ogg muxer are only touched by that thread (or after it has been joined).
 */
class VoiceRecorder {
    private var audioRecord: AudioRecord? = null
    private var encoder: OpusEncoder? = null
    private var oggWriter: OggOpusWriter? = null
    private var processor: PcmAudioProcessor? = null
    private var captureThread: Thread? = null
    private var outputFile: File? = null

    private var noiseSuppressor: NoiseSuppressor? = null
    private var echoCanceler: AcousticEchoCanceler? = null
    private var automaticGainControl: AutomaticGainControl? = null

    @Volatile private var recording = false
    @Volatile private var paused = false
    @Volatile private var recordingFailure: Throwable? = null
    @Volatile private var capturedSamples = 0L
    @Volatile private var currentAmplitude = 0

    private val frameBuffer = ShortArray(FRAME_SAMPLES)
    private var frameFill = 0

    val isRecording: Boolean
        get() = recording

    val isPaused: Boolean
        get() = paused

    /** Stops writing captured audio without ending the recording; the microphone keeps being drained. */
    fun pause() {
        check(recording) { "No active voice recording." }
        paused = true
        currentAmplitude = 0
    }

    fun resume() {
        paused = false
    }

    @Synchronized
    fun consumePeakAmplitude(): Int {
        val peak = currentAmplitude
        currentAmplitude = 0
        return peak
    }

    @Synchronized
    fun start(
        file: File,
        profile: VoiceRecordingProfile = VoiceRecordingProfile.fromId(AppSettings.Voice.profileId),
        config: VoiceRecordingConfig = VoiceRecordingConfig(
            profile = profile,
            bitrateKbps = AppSettings.Voice.bitrateKbps,
            noiseSuppression = AppSettings.Voice.noiseSuppression,
            echoCancellation = AppSettings.Voice.echoCancellation,
            automaticGainControl = AppSettings.Voice.automaticGainControl,
        ),
    ): File {
        check(!recording && audioRecord == null) { "A voice recording is already active." }
        file.parentFile?.mkdirs()
        if (file.exists()) file.delete()

        val minBufferBytes = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
        )
        check(minBufferBytes > 0) { "This device does not support 48 kHz mono microphone capture." }

        val bufferBytes = maxOf(minBufferBytes * 2, FRAME_SAMPLES * 2 * 4)
        val capture = AudioRecord.Builder()
            .setAudioSource(
                if (profile.usesSpeechAudioSource) MediaRecorder.AudioSource.VOICE_RECOGNITION
                else MediaRecorder.AudioSource.MIC,
            )
            .setAudioFormat(
                AudioFormat.Builder()
                    .setSampleRate(SAMPLE_RATE)
                    .setChannelMask(AudioFormat.CHANNEL_IN_MONO)
                    .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .build(),
            )
            .setBufferSizeInBytes(bufferBytes)
            .build()

        check(capture.state == AudioRecord.STATE_INITIALIZED) {
            capture.release()
            "Microphone could not be initialized."
        }

        try {
            val opus = OpusEncoder(SAMPLE_RATE, CHANNELS, OpusApplication.OPUS_APPLICATION_VOIP).apply {
                setBitrate(config.bitrateKbps.coerceIn(48, 128) * 1_000)
                setComplexity(if (profile == VoiceRecordingProfile.STUDIO) 8 else 6)
                setSignalType(OpusSignal.OPUS_SIGNAL_VOICE)
            }
            val writer = OggOpusWriter(file, opus)

            audioRecord = capture
            encoder = opus
            oggWriter = writer
            processor = PcmAudioProcessor(config.profile)
            outputFile = file
            capturedSamples = 0L
            currentAmplitude = 0
            frameFill = 0
            recordingFailure = null
            paused = false

            attachCaptureEffects(capture.audioSessionId, config)
            capture.startRecording()
            recording = true
            captureThread = Thread(::captureLoop, "Yagodka-AudioRecord").apply {
                priority = Thread.MAX_PRIORITY
                start()
            }
            return file
        } catch (error: Throwable) {
            recording = false
            releaseResources()
            file.delete()
            throw error
        }
    }

    @Synchronized
    fun stop(): File {
        check(audioRecord != null) { "No active voice recording." }
        val file = checkNotNull(outputFile)
        recording = false
        runCatching { audioRecord?.stop() }

        try {
            joinCaptureThread()
            recordingFailure?.let { throw IllegalStateException("Audio capture failed.", it) }
            if (capturedSamples <= 0L) {
                throw IllegalStateException("No audio was captured.")
            }

            if (frameFill > 0) {
                frameBuffer.fill(0, frameFill, FRAME_SAMPLES)
                encodeFrame()
                frameFill = 0
            }

            // Flush Opus look-ahead; Ogg final granule trims the encoder padding.
            val lookahead = checkNotNull(encoder).lookahead
            val flushFrames = ceil(lookahead.toDouble() / FRAME_SAMPLES).toInt().coerceAtLeast(1)
            repeat(flushFrames) {
                frameBuffer.fill(0)
                encodeFrame()
            }

            checkNotNull(oggWriter).finish(capturedSamples)
            return file
        } catch (error: Throwable) {
            file.delete()
            throw error
        } finally {
            outputFile = null
            releaseResources()
        }
    }

    @Synchronized
    fun cancel() {
        recording = false
        runCatching { audioRecord?.stop() }
        try {
            joinCaptureThread()
        } finally {
            outputFile?.delete()
            outputFile = null
            releaseResources()
        }
    }

    private fun captureLoop() {
        val capture = audioRecord ?: return
        try {
            while (recording) {
                val read = capture.read(
                    frameBuffer,
                    frameFill,
                    FRAME_SAMPLES - frameFill,
                    AudioRecord.READ_BLOCKING,
                )
                if (read < 0) {
                    if (recording) throw IllegalStateException("AudioRecord read failed: $read")
                    break
                }
                if (read == 0) continue
                if (paused) continue

                capturedSamples += read
                for (index in frameFill until frameFill + read) {
                    val sample = frameBuffer[index].toInt()
                    currentAmplitude = maxOf(currentAmplitude, kotlin.math.abs(sample))
                }
                frameFill += read

                if (frameFill == FRAME_SAMPLES) {
                    encodeFrame()
                    frameFill = 0
                }
            }
        } catch (error: Throwable) {
            if (recording) recordingFailure = error
            recording = false
        }
    }

    private fun encodeFrame() {
        val pcm = frameBuffer
        processor?.processInPlace(pcm)
        val packet = ByteArray(MAX_OPUS_PACKET_BYTES)
        val packetSize = checkNotNull(encoder).encode(
            pcm,
            0,
            FRAME_SAMPLES,
            packet,
            0,
            packet.size,
        )
        check(packetSize > 0) { "Opus encoder returned an invalid packet size: $packetSize" }
        checkNotNull(oggWriter).writePacket(packet.copyOf(packetSize))
    }

    private fun attachCaptureEffects(audioSessionId: Int, config: VoiceRecordingConfig) {
        if (config.noiseSuppression && NoiseSuppressor.isAvailable()) {
            noiseSuppressor = runCatching {
                NoiseSuppressor.create(audioSessionId)?.apply { enabled = true }
            }.getOrNull()
        }
        if (config.echoCancellation && AcousticEchoCanceler.isAvailable()) {
            echoCanceler = runCatching {
                AcousticEchoCanceler.create(audioSessionId)?.apply { enabled = true }
            }.getOrNull()
        }
        if (config.automaticGainControl && AutomaticGainControl.isAvailable()) {
            automaticGainControl = runCatching {
                AutomaticGainControl.create(audioSessionId)?.apply { enabled = true }
            }.getOrNull()
        }
    }

    private fun joinCaptureThread() {
        val thread = captureThread
        captureThread = null
        if (thread != null && thread !== Thread.currentThread()) {
            thread.join(CAPTURE_JOIN_TIMEOUT_MS)
            check(!thread.isAlive) { "Audio capture thread did not stop in time." }
        }
    }

    private fun releaseResources() {
        recording = false
        runCatching { noiseSuppressor?.release() }
        runCatching { echoCanceler?.release() }
        runCatching { automaticGainControl?.release() }
        noiseSuppressor = null
        echoCanceler = null
        automaticGainControl = null

        runCatching { audioRecord?.release() }
        audioRecord = null
        runCatching { oggWriter?.close() }
        oggWriter = null
        encoder = null
        processor = null
        captureThread = null
        frameFill = 0
    }

    private companion object {
        const val SAMPLE_RATE = 48_000
        const val CHANNELS = 1
        const val FRAME_SAMPLES = 960
        const val MAX_OPUS_PACKET_BYTES = 1_275
        const val CAPTURE_JOIN_TIMEOUT_MS = 3_000L
    }
}
