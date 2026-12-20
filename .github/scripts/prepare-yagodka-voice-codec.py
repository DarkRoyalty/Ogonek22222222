#!/usr/bin/env python3
"""Replace the temporary recorder with AudioRecord -> MediaCodec Opus -> OGG."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
target = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt"
target.parent.mkdir(parents=True, exist_ok=True)

target.write_text(r'''package dev.meloda.fast.messageshistory.voice

import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaCodec
import android.media.MediaFormat
import android.media.MediaMuxer
import android.media.MediaRecorder
import android.os.Build
import java.io.File
import java.util.UUID
import java.util.concurrent.atomic.AtomicBoolean
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlin.math.abs
import kotlin.math.max

/**
 * Records 16 kHz mono PCM from AudioRecord, encodes Opus with the platform
 * MediaCodec encoder, and muxes an OGG file accepted by VK audio_message.
 */
class YagodkaVoiceRecorder(context: Context) {

    private val appContext = context.applicationContext
    private val running = AtomicBoolean(false)

    @Volatile private var audioRecord: AudioRecord? = null
    @Volatile private var encoder: MediaCodec? = null
    @Volatile private var muxer: MediaMuxer? = null
    @Volatile private var worker: Thread? = null
    @Volatile private var workerError: Throwable? = null
    @Volatile private var latestAmplitude: Int = 0
    @Volatile private var stoppedAtMillis: Long = 0L

    private var outputFile: File? = null
    private var startedAtMillis: Long = 0L

    val isRecording: Boolean
        get() = running.get()

    fun start(): File {
        check(Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            "Запись голосовых сообщений в OGG/Opus требует Android 10 или новее."
        }
        check(!running.get() && worker == null) { "Запись уже выполняется." }

        val directory = File(appContext.cacheDir, "yagodka-voice").apply {
            if (!exists() && !mkdirs()) error("Не удалось создать папку голосовых сообщений.")
        }
        val file = File(directory, "voice-" + UUID.randomUUID() + ".ogg")
        val minBuffer = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        check(minBuffer > 0) { "Устройство не поддерживает запись PCM 16 кГц." }

        val record = AudioRecord(
            MediaRecorder.AudioSource.MIC,
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            max(minBuffer * 2, PCM_BUFFER_BYTES * 2)
        )
        check(record.state == AudioRecord.STATE_INITIALIZED) {
            runCatching { record.release() }
            "Не удалось инициализировать микрофон."
        }

        var codec: MediaCodec? = null
        var outputMuxer: MediaMuxer? = null
        try {
            val format = MediaFormat.createAudioFormat(MIME_OPUS, SAMPLE_RATE, CHANNEL_COUNT).apply {
                setInteger(MediaFormat.KEY_BIT_RATE, BIT_RATE)
                setInteger(MediaFormat.KEY_MAX_INPUT_SIZE, PCM_BUFFER_BYTES)
            }
            codec = MediaCodec.createEncoderByType(MIME_OPUS)
            codec.configure(format, null, null, MediaCodec.CONFIGURE_FLAG_ENCODE)
            outputMuxer = MediaMuxer(file.absolutePath, MediaMuxer.OutputFormat.MUXER_OUTPUT_OGG)

            codec.start()
            record.startRecording()

            audioRecord = record
            encoder = codec
            muxer = outputMuxer
            outputFile = file
            workerError = null
            latestAmplitude = 0
            startedAtMillis = System.currentTimeMillis()
            stoppedAtMillis = 0L
            running.set(true)

            worker = Thread({ encodeLoop() }, "YagodkaVoiceOpusEncoder").apply {
                isDaemon = true
                start()
            }
            return file
        } catch (error: Throwable) {
            running.set(false)
            runCatching { record.stop() }
            runCatching { record.release() }
            runCatching { codec?.stop() }
            runCatching { codec?.release() }
            runCatching { outputMuxer?.release() }
            file.delete()
            audioRecord = null
            encoder = null
            muxer = null
            outputFile = null
            throw error
        }
    }

    private fun encodeLoop() {
        val record = audioRecord ?: return
        val codec = encoder ?: return
        val outputMuxer = muxer ?: return
        val pcmBuffer = ByteArray(PCM_BUFFER_BYTES)
        val bufferInfo = MediaCodec.BufferInfo()
        var inputFinished = false
        var muxerStarted = false
        var audioTrack = -1
        val startedNanos = System.nanoTime()

        try {
            while (true) {
                if (!inputFinished) {
                    val inputIndex = codec.dequeueInputBuffer(CODEC_TIMEOUT_US)
                    if (inputIndex >= 0) {
                        val inputBuffer = codec.getInputBuffer(inputIndex)
                            ?: throw IllegalStateException("Не удалось получить входной буфер Opus.")
                        inputBuffer.clear()

                        if (running.get()) {
                            val readBytes = record.read(
                                pcmBuffer,
                                0,
                                minOf(pcmBuffer.size, inputBuffer.remaining())
                            )
                            val presentationTimeUs = (System.nanoTime() - startedNanos) / 1_000L
                            if (readBytes > 0) {
                                updateAmplitude(pcmBuffer, readBytes)
                                inputBuffer.put(pcmBuffer, 0, readBytes)
                                codec.queueInputBuffer(inputIndex, 0, readBytes, presentationTimeUs, 0)
                            } else if (!running.get()) {
                                codec.queueInputBuffer(
                                    inputIndex, 0, 0, presentationTimeUs,
                                    MediaCodec.BUFFER_FLAG_END_OF_STREAM
                                )
                                inputFinished = true
                            } else if (readBytes < 0) {
                                throw IllegalStateException("Ошибка чтения микрофона: " + readBytes)
                            } else {
                                codec.queueInputBuffer(inputIndex, 0, 0, presentationTimeUs, 0)
                            }

                            if (System.currentTimeMillis() - startedAtMillis >= MAX_DURATION_MILLIS) {
                                running.set(false)
                                stoppedAtMillis = System.currentTimeMillis()
                                runCatching { record.stop() }
                            }
                        } else {
                            codec.queueInputBuffer(
                                inputIndex,
                                0,
                                0,
                                (System.nanoTime() - startedNanos) / 1_000L,
                                MediaCodec.BUFFER_FLAG_END_OF_STREAM
                            )
                            inputFinished = true
                        }
                    }
                }

                when (val outputIndex = codec.dequeueOutputBuffer(bufferInfo, CODEC_TIMEOUT_US)) {
                    MediaCodec.INFO_TRY_AGAIN_LATER -> Unit

                    MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> {
                        audioTrack = outputMuxer.addTrack(codec.outputFormat)
                        outputMuxer.start()
                        muxerStarted = true
                    }

                    else -> if (outputIndex >= 0) {
                        val outputBuffer = codec.getOutputBuffer(outputIndex)
                        if (
                            bufferInfo.size > 0 &&
                            outputBuffer != null &&
                            muxerStarted &&
                            bufferInfo.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG == 0
                        ) {
                            outputBuffer.position(bufferInfo.offset)
                            outputBuffer.limit(bufferInfo.offset + bufferInfo.size)
                            outputMuxer.writeSampleData(audioTrack, outputBuffer, bufferInfo)
                        }
                        val endOfStream =
                            bufferInfo.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0
                        codec.releaseOutputBuffer(outputIndex, false)
                        if (endOfStream) break
                    }
                }
            }
        } catch (error: Throwable) {
            workerError = error
            running.set(false)
        } finally {
            if (muxerStarted) runCatching { outputMuxer.stop() }
            runCatching { outputMuxer.release() }
            runCatching { codec.stop() }
            runCatching { codec.release() }
            muxer = null
            encoder = null
        }
    }

    private fun updateAmplitude(buffer: ByteArray, length: Int) {
        var peak = 0
        var index = 0
        while (index + 1 < length) {
            val sample = ((buffer[index + 1].toInt() shl 8) or (buffer[index].toInt() and 0xff)).toShort().toInt()
            peak = max(peak, abs(sample))
            index += 2
        }
        latestAmplitude = peak.coerceIn(0, 32_767)
    }

    fun elapsedMillis(): Long {
        if (startedAtMillis <= 0L) return 0L
        val endTime = stoppedAtMillis.takeIf { it > 0L } ?: System.currentTimeMillis()
        return (endTime - startedAtMillis).coerceAtLeast(0L)
    }

    fun readAmplitude(): Int = latestAmplitude

    suspend fun stop(): File? = withContext(Dispatchers.IO) {
        val file = outputFile ?: return@withContext null
        if (running.getAndSet(false) && stoppedAtMillis == 0L) {
            stoppedAtMillis = System.currentTimeMillis()
        }
        runCatching { audioRecord?.stop() }
        worker?.join(WORKER_JOIN_TIMEOUT_MILLIS)

        val duration = elapsedMillis()
        val error = workerError
        releaseAudioRecord()
        outputFile = null
        startedAtMillis = 0L
        stoppedAtMillis = 0L
        latestAmplitude = 0

        if (
            worker?.isAlive == true ||
            error != null ||
            duration < MIN_DURATION_MILLIS ||
            duration > MAX_DURATION_MILLIS ||
            !file.isFile ||
            file.length() <= 0L ||
            file.length() > MAX_FILE_BYTES
        ) {
            file.delete()
            worker = null
            return@withContext null
        }
        worker = null
        file
    }

    fun cancel() {
        val file = outputFile
        val activeWorker = worker
        if (file == null && activeWorker == null) return
        running.set(false)
        runCatching { audioRecord?.stop() }
        Thread({
            runCatching { activeWorker?.join(WORKER_JOIN_TIMEOUT_MILLIS) }
            releaseAudioRecord()
            file?.delete()
            if (worker === activeWorker) worker = null
            if (outputFile === file) outputFile = null
            startedAtMillis = 0L
            stoppedAtMillis = 0L
            latestAmplitude = 0
        }, "YagodkaVoiceCancelCleanup").apply {
            isDaemon = true
            start()
        }
    }

    private fun releaseAudioRecord() {
        runCatching { audioRecord?.release() }
        audioRecord = null
    }

    companion object {
        private const val MIME_OPUS = "audio/opus"
        private const val SAMPLE_RATE = 16_000
        private const val CHANNEL_COUNT = 1
        private const val BIT_RATE = 16_000
        private const val PCM_BUFFER_BYTES = 4_096
        private const val CODEC_TIMEOUT_US = 10_000L
        private const val WORKER_JOIN_TIMEOUT_MILLIS = 5_000L
        const val MAX_DURATION_MILLIS = 60_000L
        const val MAX_FILE_BYTES = 5L * 1024L * 1024L
        const val MIN_DURATION_MILLIS = 500L
    }
}
''', encoding="utf-8")

print("Installed AudioRecord -> MediaCodec Opus -> OGG voice recording.")
