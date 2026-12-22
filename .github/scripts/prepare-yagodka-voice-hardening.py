#!/usr/bin/env python3
"""Harden VK voice capture, OGG/Opus upload validation and chat playback."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, label: str) -> None:
    target = root / relative
    source = target.read_text(encoding="utf-8")
    if old not in source and new in source:
        return
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: {label}: expected one anchor, found {count}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")


files = "core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt"
patch(
    files,
    '            require(file.isFile && file.length() > 0L) { "Голосовой файл пуст или недоступен." }\n',
    '            require(file.isFile && file.length() > 0L) { "Голосовой файл пуст или недоступен." }\n'
    '            requireOggOpus(file)\n',
    "validate OGG/Opus before VK upload"
)
patch(
    files,
    "    private fun <T : Any> ApiResult<T, RestApiError>.requireSuccess(): T =\n",
    """    private fun requireOggOpus(file: File) {
        require(file.extension.equals("ogg", ignoreCase = true)) {
            "VK audio_message принимает только OGG/Opus. Файл M4A/AAC не переименовывается и не отправляется как OGG."
        }
        val header = ByteArray(256)
        file.inputStream().use { input ->
            var offset = 0
            while (offset < header.size) {
                val count = input.read(header, offset, header.size - offset)
                if (count <= 0) break
                offset += count
            }
        }
        val signature = String(header, Charsets.ISO_8859_1)
        require(signature.startsWith("OggS") && signature.contains("OpusHead")) {
            "Файл имеет расширение OGG, но внутри не обнаружен контейнер OGG/Opus."
        }
    }

    private fun <T : Any> ApiResult<T, RestApiError>.requireSuccess(): T =
""",
    "validate OGG container and Opus codec signature"
)

vm = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
patch(
    vm,
    '            val target = File(directory, "failed-${System.currentTimeMillis()}.ogg")\n',
    '            val extension = file.extension.takeIf { it.isNotBlank() } ?: "audio"\n'
    '            val target = File(directory, "failed-${System.currentTimeMillis()}.$extension")\n',
    "preserve original failed voice file format"
)

patch(
    vm,
    """    private val sendingVoiceFiles = mutableSetOf<String>()
    private val sentVoiceFiles = mutableSetOf<String>()""",
    """    private val sendingVoiceFiles = mutableSetOf<String>()
    private val sentVoiceFiles = mutableSetOf<String>()
    private val voiceRandomIds = mutableMapOf<String, Long>()""",
    "stable random ids for retry-safe voice sends"
)
patch(
    vm,
    """        viewModelScope.launch {
            try {
                val voiceMessage = filesRepository.uploadVoiceMessage(peerId, file)
                sendMessage(
                    attachments = listOf(voiceMessage),
                    messageText = null,
                    onSuccess = {
                        sentVoiceFiles.add(key)
""",
    """        val randomKey = "$peerId:$key"
        val stableRandomId = voiceRandomIds.getOrPut(randomKey) { Random.nextInt().toLong() }
        viewModelScope.launch {
            try {
                val voiceMessage = filesRepository.uploadVoiceMessage(peerId, file)
                sendMessage(
                    attachments = listOf(voiceMessage),
                    messageText = null,
                    randomId = stableRandomId,
                    onSuccess = {
                        sentVoiceFiles.add(key)
                        voiceRandomIds.remove(randomKey)
""",
    "reuse one messages.send random_id across voice retries"
)
patch(
    vm,
    """        messageText: String? = screenState.value.message.text,
        onSuccess: VoiceSendCompletion = {},""",
    """        messageText: String? = screenState.value.message.text,
        randomId: Long? = null,
        onSuccess: VoiceSendCompletion = {},""",
    "optional stable random id in existing sendMessage helper"
)
patch(
    vm,
    "randomId = Random.nextInt().toLong(),",
    "randomId = randomId ?: Random.nextInt().toLong(),",
    "apply stable random id to optimistic and VK send"
)

recorder = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoiceRecorder.kt"
patch(
    recorder,
    """    @Volatile private var latestAmplitude: Int = 0
    @Volatile private var stoppedAtMillis: Long = 0L
""",
    """    @Volatile private var latestAmplitude: Int = 0
    @Volatile private var stoppedAtMillis: Long = 0L
    @Volatile private var paused: Boolean = false
    @Volatile private var pausedAtMillis: Long = 0L
    @Volatile private var totalPausedMillis: Long = 0L
""",
    "recorder pause state"
)
patch(
    recorder,
    """    val isRecording: Boolean
        get() = running.get()

    fun start(): File {
""",
    """    val isRecording: Boolean
        get() = running.get()

    val isPaused: Boolean
        get() = paused

    fun pause() {
        check(running.get()) { "Нет активной записи." }
        if (!paused) {
            pausedAtMillis = System.currentTimeMillis()
            paused = true
            latestAmplitude = 0
        }
    }

    fun resume() {
        if (running.get() && paused) {
            val now = System.currentTimeMillis()
            if (pausedAtMillis > 0L) totalPausedMillis += (now - pausedAtMillis).coerceAtLeast(0L)
            pausedAtMillis = 0L
            paused = false
        }
    }

    fun start(): File {
""",
    "recorder pause and resume controls"
)
patch(
    recorder,
    """            latestAmplitude = 0
            startedAtMillis = System.currentTimeMillis()
            stoppedAtMillis = 0L
""",
    """            latestAmplitude = 0
            startedAtMillis = System.currentTimeMillis()
            stoppedAtMillis = 0L
            paused = false
            pausedAtMillis = 0L
            totalPausedMillis = 0L
""",
    "reset pause state on new recording"
)
patch(
    recorder,
    """                        if (running.get()) {
                            val readBytes = record.read(
""",
    """                        if (running.get() && paused) {
                            codec.queueInputBuffer(
                                inputIndex,
                                0,
                                0,
                                (System.nanoTime() - startedNanos) / 1_000L,
                                0
                            )
                            Thread.sleep(25L)
                        } else if (running.get()) {
                            val readBytes = record.read(
""",
    "discard microphone input while paused"
)
patch(
    recorder,
    "if (System.currentTimeMillis() - startedAtMillis >= MAX_DURATION_MILLIS) {",
    "if (elapsedMillis() >= MAX_DURATION_MILLIS) {",
    "exclude paused time from maximum recording duration"
)
patch(
    recorder,
    """        if (running.getAndSet(false) && stoppedAtMillis == 0L) {
            stoppedAtMillis = System.currentTimeMillis()
        }
        runCatching { audioRecord?.stop() }
""",
    """        if (running.getAndSet(false) && stoppedAtMillis == 0L) {
            val now = System.currentTimeMillis()
            if (paused && pausedAtMillis > 0L) {
                totalPausedMillis += (now - pausedAtMillis).coerceAtLeast(0L)
            }
            paused = false
            pausedAtMillis = 0L
            stoppedAtMillis = now
        }
        runCatching { audioRecord?.stop() }
""",
    "finalize pause accounting before stop"
)
patch(
    recorder,
    """        stoppedAtMillis = 0L
        latestAmplitude = 0

        if (
""",
    """        stoppedAtMillis = 0L
        latestAmplitude = 0
        paused = false
        pausedAtMillis = 0L
        totalPausedMillis = 0L

        if (
""",
    "clear pause accounting after stop"
)
patch(
    recorder,
    """            stoppedAtMillis = 0L
            latestAmplitude = 0
        }, "YagodkaVoiceCancelCleanup")""",
    """            stoppedAtMillis = 0L
            latestAmplitude = 0
            paused = false
            pausedAtMillis = 0L
            totalPausedMillis = 0L
        }, "YagodkaVoiceCancelCleanup")""",
    "clear pause accounting after cancel"
)
patch(
    recorder,
    """        val endTime = stoppedAtMillis.takeIf { it > 0L } ?: System.currentTimeMillis()
        return (endTime - startedAtMillis).coerceAtLeast(0L)
""",
    """        val endTime = stoppedAtMillis.takeIf { it > 0L } ?: System.currentTimeMillis()
        val activePause = if (paused && pausedAtMillis > 0L) {
            (endTime - pausedAtMillis).coerceAtLeast(0L)
        } else 0L
        return (endTime - startedAtMillis - totalPausedMillis - activePause).coerceAtLeast(0L)
""",
    "pause-aware recording timer"
)

input_bar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
patch(
    input_bar,
    "import androidx.compose.material3.Text\n",
    "import androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\n",
    "voice controls TextButton import"
)
patch(
    input_bar,
    "import androidx.compose.runtime.remember\n",
    "import androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\n",
    "voice controls coroutine scope import"
)
patch(
    input_bar,
    "import kotlinx.coroutines.delay\n",
    "import kotlinx.coroutines.delay\nimport kotlinx.coroutines.launch\n",
    "voice controls launch import"
)
patch(
    input_bar,
    """    val density = LocalDensity.current
    val voiceRecorder = remember(context) { YagodkaVoiceRecorder(context) }
    var isRecordingVoice by remember { mutableStateOf(false) }
    var recordingElapsedMillis by remember { mutableStateOf(0L) }
""",
    """    val density = LocalDensity.current
    val recordingScope = rememberCoroutineScope()
    val voiceRecorder = remember(context) { YagodkaVoiceRecorder(context) }
    var isRecordingVoice by remember { mutableStateOf(false) }
    var isVoicePaused by remember { mutableStateOf(false) }
    var isVoiceFinishing by remember { mutableStateOf(false) }
    var recordingElapsedMillis by remember { mutableStateOf(0L) }
""",
    "voice controls state"
)
patch(
    input_bar,
    """    LaunchedEffect(isRecordingVoice) {
        while (isRecordingVoice) {
            recordingElapsedMillis = voiceRecorder.elapsedMillis()
            amplitudeSamples = (amplitudeSamples + voiceRecorder.readAmplitude()).takeLast(24)
            delay(50)
        }
    }
""",
    """    LaunchedEffect(isRecordingVoice, isVoicePaused) {
        while (isRecordingVoice && !isVoicePaused) {
            recordingElapsedMillis = voiceRecorder.elapsedMillis()
            amplitudeSamples = (amplitudeSamples + voiceRecorder.readAmplitude()).takeLast(24)
            delay(50)
        }
    }
""",
    "pause-aware composer timer and waveform"
)
patch(
    input_bar,
    """                                    onTap = { onActionButtonClicked() },
                                    onLongPress = {
                                        if (actionMode != ActionMode.RECORD_AUDIO) {
""",
    """                                    onTap = { if (!isRecordingVoice) onActionButtonClicked() },
                                    onLongPress = {
                                        if (isRecordingVoice || isVoiceFinishing) return@detectTapGestures
                                        if (actionMode != ActionMode.RECORD_AUDIO) {
""",
    "guard composer recording start"
)
patch(
    input_bar,
    """                                        isRecordingVoice = started
                                    },
                                    onPress = {
                                        val released = tryAwaitRelease()
                                        if (isRecordingVoice) {
                                            isRecordingVoice = false
                                            if (released) {
                                                val recordedFile = voiceRecorder.stop()
                                                if (recordedFile != null) {
                                                    onVoiceMessageRecorded(recordedFile)
                                                } else {
                                                    Toast.makeText(context, "Запись слишком короткая или превышает допустимый размер.", Toast.LENGTH_SHORT).show()
                                                }
                                            } else {
                                                voiceRecorder.cancel()
                                            }
                                            recordingElapsedMillis = 0L
                                            amplitudeSamples = emptyList()
                                        }
                                    }
""",
    """                                        isRecordingVoice = started
                                        isVoicePaused = false
                                        recordingElapsedMillis = 0L
                                        amplitudeSamples = emptyList()
                                    },
                                    onPress = {
                                        val released = tryAwaitRelease()
                                        if (!released && isRecordingVoice && !isVoiceFinishing) {
                                            voiceRecorder.cancel()
                                            isRecordingVoice = false
                                            isVoicePaused = false
                                            recordingElapsedMillis = 0L
                                            amplitudeSamples = emptyList()
                                        }
                                    }
""",
    "keep recording after release and cancel only on gesture cancellation"
)
patch(
    input_bar,
    """        AnimatedVisibility(visible = isRecordingVoice) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "●  ЗАПИСЬ  ·  ${formatVoiceDuration(recordingElapsedMillis)}",
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.labelLarge
                )
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = "Отпустите — отправить  ·  Смахните — отменить",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.labelSmall
                )
            }
        }
""",
    """        AnimatedVisibility(visible = isRecordingVoice) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 6.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = "●  ${if (isVoicePaused) "ПАУЗА" else "ЗАПИСЬ"}  ·  ${formatVoiceDuration(recordingElapsedMillis)}",
                        color = if (isVoicePaused) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error,
                        style = MaterialTheme.typography.labelLarge
                    )
                    Spacer(modifier = Modifier.weight(1f))
                    TextButton(
                        enabled = !isVoiceFinishing,
                        onClick = {
                            if (isVoicePaused) {
                                voiceRecorder.resume()
                                isVoicePaused = false
                            } else {
                                voiceRecorder.pause()
                                isVoicePaused = true
                            }
                        }
                    ) {
                        Text(if (isVoicePaused) "Продолжить" else "Пауза")
                    }
                    TextButton(
                        enabled = !isVoiceFinishing,
                        onClick = {
                            voiceRecorder.cancel()
                            isRecordingVoice = false
                            isVoicePaused = false
                            recordingElapsedMillis = 0L
                            amplitudeSamples = emptyList()
                        }
                    ) {
                        Text("Отмена", color = MaterialTheme.colorScheme.error)
                    }
                    TextButton(
                        enabled = !isVoiceFinishing,
                        onClick = {
                            if (isVoiceFinishing) return@TextButton
                            isVoiceFinishing = true
                            recordingScope.launch {
                                try {
                                    val recordedFile = voiceRecorder.stop()
                                    if (recordedFile != null) {
                                        onVoiceMessageRecorded(recordedFile)
                                    } else {
                                        Toast.makeText(context, "Запись слишком короткая или превышает допустимый размер.", Toast.LENGTH_SHORT).show()
                                    }
                                } catch (error: Exception) {
                                    Toast.makeText(context, error.message ?: "Не удалось завершить запись.", Toast.LENGTH_LONG).show()
                                } finally {
                                    isRecordingVoice = false
                                    isVoicePaused = false
                                    isVoiceFinishing = false
                                    recordingElapsedMillis = 0L
                                    amplitudeSamples = emptyList()
                                }
                            }
                        }
                    ) {
                        Text("Отправить", color = MaterialTheme.colorScheme.primary)
                    }
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(3.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    amplitudeSamples.forEach { amplitude ->
                        Box(
                            modifier = Modifier
                                .size(width = 3.dp, height = (4 + (amplitude / 1400).coerceIn(0, 20)).dp)
                                .clip(CircleShape)
                                .background(MaterialTheme.colorScheme.primary)
                        )
                    }
                }
            }
        }
""",
    "composer recording waveform and pause cancel send controls"
)

attachments = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/Attachments.kt"
patch(
    attachments,
    ".let { amplifyWaveform(it, audioMessage.waveform.max()) }",
    ".let { amplifyWaveform(it, audioMessage.waveform.maxOrNull() ?: 1) }",
    "empty waveform safety"
)

audio = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt"
patch(
    audio,
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.draw.clip\nimport androidx.compose.ui.draw.shadow\n",
    "voice player glow import"
)
patch(
    audio,
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.Brush\n",
    "voice player gradient import"
)
patch(
    audio,
    "backgroundColor: Color = MaterialTheme.colorScheme.primaryContainer,",
    "backgroundColor: Color = Color.Transparent,",
    "transparent voice surface"
)
patch(
    audio,
    """.clip(CircleShape)
                    .background(MaterialTheme.colorScheme.inversePrimary)
                    .size(34.dp)""",
    """.shadow(12.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
                    .clip(CircleShape)
                    .background(Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))))
                    .size(34.dp)""",
    "gradient glowing play button"
)
patch(
    audio,
    """                            isPlaying || positionMs > 0L -> formatAudioTime(positionMs)
                            else -> formatAudioTime(totalMs)""",
    """                            isPlaying || positionMs > 0L -> "${formatAudioTime(positionMs)} / ${formatAudioTime(totalMs)}"
                            else -> formatAudioTime(totalMs)""",
    "show current and total voice duration"
)

voice_player = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoicePlayer.kt"
patch(
    voice_player,
    """                override fun onPlaybackStateChanged(playbackState: Int) {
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
""",
    """                override fun onPlaybackStateChanged(playbackState: Int) {
                    if (playbackState == Player.STATE_ENDED) {
                        created.removeListener(this)
                        if (exoPlayer === created) exoPlayer = null
                        created.release()
                        mutableState.value = YagodkaVoicePlaybackState()
                        return
                    }
                    val duration = created.duration
                        .takeIf { it != C.TIME_UNSET }
                        ?.coerceAtLeast(0L) ?: 0L
                    mutableState.value = mutableState.value.copy(
                        isReady = playbackState == Player.STATE_READY,
                        durationMs = duration,
                        isPlaying = created.isPlaying,
                        positionMs = mutableState.value.positionMs
                    )
                }
""",
    "release shared player after playback completes"
)

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
patch(
    route,
    "import androidx.compose.runtime.Composable\n",
    "import androidx.compose.runtime.Composable\nimport androidx.compose.runtime.DisposableEffect\n",
    "voice route disposal import"
)
patch(
    route,
    "import dev.meloda.fast.messageshistory.MessagesHistoryViewModelImpl\n",
    "import dev.meloda.fast.messageshistory.MessagesHistoryViewModelImpl\nimport dev.meloda.fast.messageshistory.voice.YagodkaVoicePlayer\n",
    "voice route player import"
)
patch(
    route,
    "    val screenState by viewModel.screenState.collectAsStateWithLifecycle()\n",
    "    DisposableEffect(Unit) {\n        onDispose { YagodkaVoicePlayer.release() }\n    }\n\n    val screenState by viewModel.screenState.collectAsStateWithLifecycle()\n",
    "release voice player when conversation closes"
)

print("Voice hardening applied: pause/resume, visible waveform controls, OGG/Opus validation, retry extension preservation and player cleanup.")
