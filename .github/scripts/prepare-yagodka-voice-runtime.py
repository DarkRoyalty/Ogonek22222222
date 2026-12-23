#!/usr/bin/env python3
"""Install shared Media3 voice playback and on-demand local Vosk transcription."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(path: str, old: str, new: str, label: str) -> None:
    target = root / path
    source = target.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor in {path}, found {count}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")


patch(
    "gradle/libs.versions.toml",
    'okhttp = "5.4.0"',
    'okhttp = "5.4.0"\nmedia3 = "1.11.1"\nvosk = "0.3.47"',
    "media and Vosk versions"
)
patch(
    "gradle/libs.versions.toml",
    'okhttp = { module = "com.squareup.okhttp3:okhttp", version.ref = "okhttp" }',
    'okhttp = { module = "com.squareup.okhttp3:okhttp", version.ref = "okhttp" }\nmedia3-exoplayer = { module = "androidx.media3:media3-exoplayer", version.ref = "media3" }\nvosk-android = { module = "com.alphacephei:vosk-android", version.ref = "vosk" }',
    "media and Vosk libraries"
)
patch(
    "feature/messageshistory/build.gradle.kts",
    "    implementation(libs.eithernet)",
    "    implementation(libs.eithernet)\n    implementation(libs.media3.exoplayer)\n    implementation(libs.vosk.android)",
    "voice runtime dependencies"
)

voice_dir = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice"
voice_dir.mkdir(parents=True, exist_ok=True)

(voice_dir / "YagodkaVoicePlayer.kt").write_text(r'''package dev.meloda.fast.messageshistory.voice

import android.content.Context
import androidx.media3.common.C
import androidx.media3.common.MediaItem
import androidx.media3.common.MediaMetadata
import androidx.media3.common.PlaybackException
import androidx.media3.common.PlaybackParameters
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

data class YagodkaAudioQueueItem(
    val id: String,
    val title: String,
    val uri: String
)

data class YagodkaVoicePlaybackState(
    val mediaUrl: String? = null,
    val currentTitle: String = "",
    val currentIndex: Int = 0,
    val queue: List<YagodkaAudioQueueItem> = emptyList(),
    val source: String? = null,
    val isPlaying: Boolean = false,
    val isReady: Boolean = false,
    val positionMs: Long = 0L,
    val durationMs: Long = 0L,
    val speed: Float = 1f,
    val shuffleEnabled: Boolean = false,
    val repeatOneEnabled: Boolean = false,
    val hasError: Boolean = false
)

/**
 * Shared Media3 playback engine.
 * Voice bubbles and the local music center use this facade; recording and VK upload stay separate.
 */
object YagodkaVoicePlayer {
    private var exoPlayer: ExoPlayer? = null
    private val mutableState = MutableStateFlow(YagodkaVoicePlaybackState())
    val state: StateFlow<YagodkaVoicePlaybackState> = mutableState.asStateFlow()

    private fun getPlayer(context: Context): ExoPlayer {
        exoPlayer?.let { return it }
        return ExoPlayer.Builder(context.applicationContext).build().also { created ->
            created.addListener(object : Player.Listener {
                override fun onIsPlayingChanged(isPlaying: Boolean) = syncState(created)

                override fun onPlaybackStateChanged(playbackState: Int) {
                    val duration = created.duration
                        .takeIf { it != C.TIME_UNSET }
                        ?.coerceAtLeast(0L) ?: 0L
                    mutableState.value = mutableState.value.copy(
                        isReady = playbackState == Player.STATE_READY,
                        durationMs = duration,
                        isPlaying = created.isPlaying,
                        positionMs = if (playbackState == Player.STATE_ENDED) 0L else mutableState.value.positionMs
                    )
                }

                override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) = syncState(created)

                override fun onPlayerError(error: PlaybackException) {
                    mutableState.value = mutableState.value.copy(
                        isPlaying = false,
                        isReady = false,
                        hasError = true
                    )
                }
            })
            exoPlayer = created
        }
    }

    private fun syncState(player: ExoPlayer) {
        val current = player.currentMediaItem
        val uri = current?.localConfiguration?.uri?.toString()
        val duration = player.duration.takeIf { it != C.TIME_UNSET }?.coerceAtLeast(0L) ?: 0L
        mutableState.value = mutableState.value.copy(
            mediaUrl = uri ?: mutableState.value.mediaUrl,
            currentTitle = current?.mediaMetadata?.title?.toString().orEmpty(),
            currentIndex = player.currentMediaItemIndex.coerceAtLeast(0),
            isPlaying = player.isPlaying,
            isReady = player.playbackState == Player.STATE_READY,
            positionMs = if (player.playbackState == Player.STATE_ENDED) 0L else player.currentPosition.coerceAtLeast(0L),
            durationMs = duration,
            speed = player.playbackParameters.speed,
            shuffleEnabled = player.shuffleModeEnabled,
            repeatOneEnabled = player.repeatMode == Player.REPEAT_MODE_ONE
        )
    }

    fun toggle(context: Context, url: String) {
        if (url.isBlank()) return
        val player = getPlayer(context)
        if (mutableState.value.mediaUrl == url && mutableState.value.source == "voice") {
            if (player.isPlaying) player.pause() else {
                if (player.playbackState == Player.STATE_ENDED) player.seekTo(0L)
                player.play()
            }
            syncState(player)
            return
        }
        val item = YagodkaAudioQueueItem(id = url, title = "Голосовое сообщение", uri = url)
        mutableState.value = YagodkaVoicePlaybackState(
            mediaUrl = url,
            currentTitle = item.title,
            queue = listOf(item),
            source = "voice",
            speed = player.playbackParameters.speed
        )
        player.setMediaItem(toMediaItem(item))
        player.prepare()
        player.play()
    }

    fun playQueue(context: Context, items: List<YagodkaAudioQueueItem>, startIndex: Int = 0) {
        if (items.isEmpty()) return
        val safeIndex = startIndex.coerceIn(items.indices)
        val player = getPlayer(context)
        mutableState.value = YagodkaVoicePlaybackState(
            mediaUrl = items[safeIndex].uri,
            currentTitle = items[safeIndex].title,
            currentIndex = safeIndex,
            queue = items,
            source = "music",
            speed = player.playbackParameters.speed,
            shuffleEnabled = player.shuffleModeEnabled,
            repeatOneEnabled = player.repeatMode == Player.REPEAT_MODE_ONE
        )
        player.setMediaItems(items.map(::toMediaItem), safeIndex, 0L)
        player.shuffleModeEnabled = mutableState.value.shuffleEnabled
        player.repeatMode = if (mutableState.value.repeatOneEnabled) Player.REPEAT_MODE_ONE else Player.REPEAT_MODE_OFF
        player.prepare()
        player.play()
    }

    private fun toMediaItem(item: YagodkaAudioQueueItem): MediaItem =
        MediaItem.Builder()
            .setMediaId(item.id)
            .setUri(item.uri)
            .setMediaMetadata(MediaMetadata.Builder().setTitle(item.title).build())
            .build()

    fun playPause(context: Context) {
        val player = getPlayer(context)
        if (player.isPlaying) player.pause() else {
            if (player.playbackState == Player.STATE_ENDED) player.seekTo(0L)
            player.play()
        }
        syncState(player)
    }

    fun seekTo(url: String, positionMs: Long) {
        if (mutableState.value.mediaUrl != url) return
        exoPlayer?.seekTo(positionMs.coerceAtLeast(0L))
        updateProgress(url)
    }

    fun seekBy(url: String, deltaMs: Long) {
        if (mutableState.value.mediaUrl != url) return
        val player = exoPlayer ?: return
        val target = (player.currentPosition + deltaMs).coerceAtLeast(0L)
        val bounded = if (player.duration != C.TIME_UNSET && player.duration > 0L) target.coerceAtMost(player.duration) else target
        player.seekTo(bounded)
        syncState(player)
    }

    fun stop(url: String? = null) {
        val player = exoPlayer ?: return
        if (url != null && mutableState.value.mediaUrl != url) return
        player.pause()
        player.seekTo(0L)
        syncState(player)
    }

    fun removeQueueItem(id: String) {
        val old = mutableState.value
        if (old.source != "music") return
        val index = old.queue.indexOfFirst { it.id == id }
        if (index < 0) return
        val updated = old.queue.filterNot { it.id == id }
        val player = exoPlayer
        if (player != null && index < player.mediaItemCount) {
            player.removeMediaItem(index)
        }
        if (updated.isEmpty()) {
            player?.clearMediaItems()
            mutableState.value = YagodkaVoicePlaybackState()
        } else {
            mutableState.value = mutableState.value.copy(queue = updated)
            player?.let(::syncState)
        }
    }

    fun setSpeed(url: String, speed: Float) {
        if (mutableState.value.mediaUrl != url) return
        setSpeedForCurrent(speed)
    }

    fun setSpeedForCurrent(speed: Float) {
        val safeSpeed = speed.coerceIn(0.5f, 2f)
        exoPlayer?.setPlaybackParameters(PlaybackParameters(safeSpeed))
        mutableState.value = mutableState.value.copy(speed = safeSpeed)
    }

    fun setShuffleEnabled(enabled: Boolean) {
        exoPlayer?.shuffleModeEnabled = enabled
        mutableState.value = mutableState.value.copy(shuffleEnabled = enabled)
    }

    fun setRepeatOneEnabled(enabled: Boolean) {
        exoPlayer?.repeatMode = if (enabled) Player.REPEAT_MODE_ONE else Player.REPEAT_MODE_OFF
        mutableState.value = mutableState.value.copy(repeatOneEnabled = enabled)
    }

    fun updateProgress(url: String) {
        if (mutableState.value.mediaUrl != url) return
        updateCurrentProgress()
    }

    fun updateCurrentProgress() {
        exoPlayer?.let(::syncState)
    }

    fun release() {
        // MessagesHistoryRoute owns only the voice-bubble lifecycle.
        // Do not tear down music playback when a conversation screen is disposed.
        if (mutableState.value.source != "voice") return
        exoPlayer?.release()
        exoPlayer = null
        mutableState.value = YagodkaVoicePlaybackState()
    }
}
''', encoding="utf-8")

(voice_dir / "YagodkaVoskTranscriber.kt").write_text(r'''package dev.meloda.fast.messageshistory.voice

import android.content.Context
import android.media.AudioFormat
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import org.vosk.Model
import org.vosk.Recognizer
import java.io.BufferedInputStream
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.util.zip.ZipInputStream

/** Optional offline transcription. Model download and loading happen only on request. */
class YagodkaVoskTranscriber(context: Context) {

    private val appContext = context.applicationContext
    private val modelDirectory = File(appContext.filesDir, "yagodka-vosk-model")
    private val extractionDirectory = File(appContext.filesDir, "yagodka-vosk-extract")

    suspend fun downloadModel(modelUrl: String): File = withContext(Dispatchers.IO) {
        require(modelUrl.startsWith("https://")) { "Модель можно загружать только по HTTPS." }
        if (modelDirectory.isDirectory && modelDirectory.list()?.isNotEmpty() == true) {
            return@withContext modelDirectory
        }

        val archive = File(appContext.cacheDir, "yagodka-vosk-model.zip")
        val connection = URL(modelUrl).openConnection() as HttpURLConnection
        try {
            connection.connectTimeout = 20_000
            connection.readTimeout = 60_000
            connection.instanceFollowRedirects = true
            connection.connect()
            if (connection.responseCode !in 200..299) {
                throw IOException("Не удалось загрузить языковую модель: ошибка HTTP.")
            }
            connection.inputStream.use { input ->
                FileOutputStream(archive).use { output ->
                    val buffer = ByteArray(DEFAULT_BUFFER_SIZE)
                    var total = 0L
                    while (true) {
                        val count = input.read(buffer)
                        if (count < 0) break
                        total += count
                        require(total <= MAX_ARCHIVE_BYTES) { "Архив языковой модели слишком большой." }
                        output.write(buffer, 0, count)
                    }
                }
            }
        } finally {
            connection.disconnect()
        }

        extractionDirectory.deleteRecursively()
        check(extractionDirectory.mkdirs()) { "Не удалось подготовить папку модели." }
        var extractedBytes = 0L
        ZipInputStream(BufferedInputStream(FileInputStream(archive))).use { zip ->
            var entry = zip.nextEntry
            while (entry != null) {
                val destination = File(extractionDirectory, entry.name)
                val rootPath = extractionDirectory.canonicalFile.path + File.separator
                val destinationPath = destination.canonicalFile.path
                require(destinationPath.startsWith(rootPath) || destinationPath == extractionDirectory.canonicalPath) {
                    "Архив модели содержит недопустимый путь."
                }
                if (entry.isDirectory) {
                    destination.mkdirs()
                } else {
                    destination.parentFile?.mkdirs()
                    FileOutputStream(destination).use { output ->
                        val buffer = ByteArray(DEFAULT_BUFFER_SIZE)
                        while (true) {
                            val count = zip.read(buffer)
                            if (count < 0) break
                            extractedBytes += count
                            require(extractedBytes <= MAX_MODEL_BYTES) {
                                "Распакованная модель превышает допустимый размер."
                            }
                            output.write(buffer, 0, count)
                        }
                    }
                }
                zip.closeEntry()
                entry = zip.nextEntry
            }
        }
        archive.delete()

        val childDirectories = extractionDirectory.listFiles()?.filter { it.isDirectory }.orEmpty()
        val modelSource = if (childDirectories.size == 1) childDirectories.first() else extractionDirectory
        modelDirectory.deleteRecursively()
        if (modelSource == extractionDirectory) {
            check(extractionDirectory.renameTo(modelDirectory)) { "Не удалось сохранить языковую модель." }
        } else {
            check(modelSource.renameTo(modelDirectory)) { "Не удалось сохранить языковую модель." }
            extractionDirectory.deleteRecursively()
        }
        modelDirectory
    }

    suspend fun transcribeOgg(audioFile: File): String = withContext(Dispatchers.IO) {
        require(audioFile.isFile && audioFile.length() > 0L) { "Голосовой файл недоступен." }
        require(modelDirectory.isDirectory) { "Сначала загрузите языковую модель." }

        val model = Model(modelDirectory.absolutePath)
        val recognizer = Recognizer(model, SAMPLE_RATE.toFloat())
        try {
            decodeIntoRecognizer(audioFile, recognizer)
            JSONObject(recognizer.finalResult).optString("text").trim()
        } finally {
            recognizer.close()
            model.close()
        }
    }

    fun deleteModel(): Boolean {
        extractionDirectory.deleteRecursively()
        return modelDirectory.deleteRecursively()
    }

    private fun decodeIntoRecognizer(audioFile: File, recognizer: Recognizer) {
        val extractor = MediaExtractor()
        var decoder: MediaCodec? = null
        try {
            extractor.setDataSource(audioFile.absolutePath)
            val audioTrack = (0 until extractor.trackCount).firstOrNull { index ->
                extractor.getTrackFormat(index).getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true
            } ?: throw IOException("В голосовом файле не найдена аудиодорожка.")

            val format = extractor.getTrackFormat(audioTrack)
            val mime = format.getString(MediaFormat.KEY_MIME)
                ?: throw IOException("Неизвестный аудиоформат.")
            extractor.selectTrack(audioTrack)
            decoder = MediaCodec.createDecoderByType(mime)
            decoder.configure(format, null, null, 0)
            decoder.start()

            val bufferInfo = MediaCodec.BufferInfo()
            var inputFinished = false
            var outputFinished = false
            var outputFormatChecked = false

            while (!outputFinished) {
                if (!inputFinished) {
                    val inputIndex = decoder.dequeueInputBuffer(CODEC_TIMEOUT_US)
                    if (inputIndex >= 0) {
                        val inputBuffer = decoder.getInputBuffer(inputIndex)
                            ?: throw IOException("Не удалось получить буфер декодера.")
                        inputBuffer.clear()
                        val sampleSize = extractor.readSampleData(inputBuffer, 0)
                        if (sampleSize < 0) {
                            decoder.queueInputBuffer(
                                inputIndex, 0, 0, 0L, MediaCodec.BUFFER_FLAG_END_OF_STREAM
                            )
                            inputFinished = true
                        } else {
                            decoder.queueInputBuffer(
                                inputIndex, 0, sampleSize, extractor.sampleTime, 0
                            )
                            extractor.advance()
                        }
                    }
                }

                when (val outputIndex = decoder.dequeueOutputBuffer(bufferInfo, CODEC_TIMEOUT_US)) {
                    MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> {
                        validatePcmFormat(decoder.outputFormat)
                        outputFormatChecked = true
                    }
                    MediaCodec.INFO_TRY_AGAIN_LATER -> Unit
                    else -> if (outputIndex >= 0) {
                        val outputBuffer = decoder.getOutputBuffer(outputIndex)
                        if (bufferInfo.size > 0 && outputBuffer != null) {
                            if (!outputFormatChecked) validatePcmFormat(decoder.outputFormat)
                            outputBuffer.position(bufferInfo.offset)
                            outputBuffer.limit(bufferInfo.offset + bufferInfo.size)
                            val pcm = ByteArray(bufferInfo.size)
                            outputBuffer.get(pcm)
                            recognizer.acceptWaveForm(pcm, pcm.size)
                        }
                        outputFinished = bufferInfo.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0
                        decoder.releaseOutputBuffer(outputIndex, false)
                    }
                }
            }
        } finally {
            runCatching { decoder?.stop() }
            runCatching { decoder?.release() }
            extractor.release()
        }
    }

    private fun validatePcmFormat(format: MediaFormat) {
        val sampleRate = format.getInteger(MediaFormat.KEY_SAMPLE_RATE)
        val channels = format.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
        val encoding = if (format.containsKey(MediaFormat.KEY_PCM_ENCODING)) {
            format.getInteger(MediaFormat.KEY_PCM_ENCODING)
        } else {
            AudioFormat.ENCODING_PCM_16BIT
        }
        require(sampleRate == SAMPLE_RATE && channels == 1 && encoding == AudioFormat.ENCODING_PCM_16BIT) {
            "Для распознавания требуется моно PCM 16 кГц."
        }
    }

    companion object {
        private const val SAMPLE_RATE = 16_000
        private const val CODEC_TIMEOUT_US = 10_000L
        private const val MAX_ARCHIVE_BYTES = 80L * 1024L * 1024L
        private const val MAX_MODEL_BYTES = 180L * 1024L * 1024L
    }
}
''', encoding="utf-8")

audio = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt"
audio.write_text(r'''package dev.meloda.fast.messageshistory.presentation.attachments

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import dev.meloda.fast.common.ImmutableList
import dev.meloda.fast.messageshistory.voice.YagodkaVoicePlayer
import dev.meloda.fast.ui.R
import dev.meloda.fast.ui.components.FastIconButton
import kotlinx.coroutines.delay

@Composable
fun AudioMessage(
    waveform: ImmutableList<WaveForm>,
    audioUrl: String,
    durationSeconds: Int,
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(22.dp),
    backgroundColor: Color = MaterialTheme.colorScheme.primaryContainer,
    strokeWidth: Dp = 2.dp,
    spacer: Dp = 1.dp,
    strokeColor: Color = MaterialTheme.colorScheme.onPrimaryContainer,
) {
    val context = LocalContext.current
    val playback by YagodkaVoicePlayer.state.collectAsState()
    val isCurrent = playback.mediaUrl == audioUrl
    val isPlaying = isCurrent && playback.isPlaying
    val isReady = isCurrent && playback.isReady
    val totalMs = if (isCurrent && playback.durationMs > 0L) {
        playback.durationMs
    } else {
        durationSeconds.coerceAtLeast(0) * 1_000L
    }
    val positionMs = if (isCurrent) playback.positionMs.coerceIn(0L, totalMs.coerceAtLeast(0L)) else 0L
    val progress = if (totalMs > 0L) (positionMs.toFloat() / totalMs).coerceIn(0f, 1f) else 0f

    LaunchedEffect(audioUrl, isCurrent, isPlaying) {
        while (isCurrent && isPlaying) {
            YagodkaVoicePlayer.updateProgress(audioUrl)
            delay(50)
        }
    }

    val playedColor = MaterialTheme.colorScheme.primary
    val remainingColor = strokeColor.copy(alpha = 0.52f)

    Box(
        modifier = modifier
            .clip(shape)
            .background(backgroundColor)
            .height(66.dp)
            .widthIn(min = 220.dp)
            .padding(horizontal = 10.dp, vertical = 7.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            FastIconButton(
                onClick = { YagodkaVoicePlayer.toggle(context, audioUrl) },
                modifier = Modifier
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.inversePrimary)
                    .size(34.dp)
                    .align(Alignment.CenterVertically)
            ) {
                Icon(
                    painter = painterResource(
                        if (isPlaying) R.drawable.ic_pause_round_24
                        else R.drawable.ic_play_arrow_fill_round_24
                    ),
                    contentDescription = if (isPlaying) "Пауза" else "Воспроизвести"
                )
            }

            Column(
                modifier = Modifier.weight(1f).padding(start = 9.dp),
                verticalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                Canvas(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(34.dp)
                        .pointerInput(audioUrl, totalMs) {
                            detectTapGestures { tap ->
                                if (totalMs > 0L) {
                                    val fraction = (tap.x / size.width).coerceIn(0f, 1f)
                                    YagodkaVoicePlayer.seekTo(audioUrl, (totalMs * fraction).toLong())
                                }
                            }
                        }
                ) {
                    if (waveform.isNotEmpty()) {
                        val step = size.width / waveform.size
                        waveform.forEachIndexed { index, form ->
                            val x = index * step + step / 2f
                            val amplitude = form.value.toFloat().coerceAtLeast(3f)
                            val half = (amplitude * 0.22f).coerceIn(2f, size.height / 2f)
                            drawLine(
                                color = if ((index + 1f) / waveform.size <= progress) playedColor else remainingColor,
                                start = Offset(x, size.height / 2f - half),
                                end = Offset(x, size.height / 2f + half),
                                strokeWidth = (strokeWidth + spacer * 0f).toPx(),
                                cap = StrokeCap.Round
                            )
                        }
                    }
                }

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        when {
                            isCurrent && playback.hasError -> "Недоступно"
                            isPlaying || positionMs > 0L -> formatAudioTime(positionMs)
                            else -> formatAudioTime(totalMs)
                        },
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                        fontWeight = FontWeight.Medium
                    )
                    if (isCurrent && !isReady && !playback.hasError) {
                        Text(
                            "  Загрузка…",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onPrimaryContainer.copy(alpha = 0.7f)
                        )
                    }
                    if (isCurrent && isReady) {
                        val nextSpeed = when (playback.speed) {
                            1f -> 1.5f
                            1.5f -> 2f
                            else -> 1f
                        }
                        TextButton(
                            onClick = { YagodkaVoicePlayer.setSpeed(audioUrl, nextSpeed) },
                            contentPadding = PaddingValues(horizontal = 6.dp, vertical = 0.dp)
                        ) {
                            Text(
                                when (playback.speed) {
                                    1.5f -> "1,5×"
                                    2f -> "2×"
                                    else -> "1×"
                                },
                                style = MaterialTheme.typography.labelSmall
                            )
                        }
                        TextButton(
                            onClick = { YagodkaVoicePlayer.seekBy(audioUrl, -10_000L) },
                            contentPadding = PaddingValues(horizontal = 3.dp, vertical = 0.dp)
                        ) { Text("−10", style = MaterialTheme.typography.labelSmall) }
                        TextButton(
                            onClick = { YagodkaVoicePlayer.stop(audioUrl) },
                            contentPadding = PaddingValues(horizontal = 3.dp, vertical = 0.dp)
                        ) { Text("Стоп", style = MaterialTheme.typography.labelSmall) }
                        TextButton(
                            onClick = { YagodkaVoicePlayer.seekBy(audioUrl, 10_000L) },
                            contentPadding = PaddingValues(horizontal = 3.dp, vertical = 0.dp)
                        ) { Text("+10", style = MaterialTheme.typography.labelSmall) }
                    }
                }
            }
        }
    }
}

private fun formatAudioTime(milliseconds: Long): String {
    val seconds = (milliseconds / 1_000L).coerceAtLeast(0L)
    return "%d:%02d".format(seconds / 60L, seconds % 60L)
}

data class WaveForm(
    val value: Int,
    val played: Boolean = false
)
''', encoding="utf-8")

print("Installed shared Media3 voice playback with speed controls and on-demand Vosk transcription.")
