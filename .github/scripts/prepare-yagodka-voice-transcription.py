#!/usr/bin/env python3
"""Expose the on-demand Russian Vosk transcriber from voice-message bubbles."""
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


transcriber = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/voice/YagodkaVoskTranscriber.kt"
patch(
    transcriber,
    "import java.util.zip.ZipInputStream",
    "import java.util.UUID\nimport java.util.zip.ZipInputStream",
    "Vosk unique temporary file import"
)
patch(
    transcriber,
    "    suspend fun downloadModel(modelUrl: String): File = withContext(Dispatchers.IO) {",
    """    fun isModelInstalled(): Boolean =
        modelDirectory.isDirectory && modelDirectory.list()?.isNotEmpty() == true

    suspend fun downloadModel(modelUrl: String): File = withContext(Dispatchers.IO) {""",
    "Vosk model state"
)
patch(
    transcriber,
    "    fun deleteModel(): Boolean {",
    """    suspend fun transcribeRemoteOgg(audioUrl: String): String = withContext(Dispatchers.IO) {
        require(audioUrl.startsWith("https://")) { "Ссылка на голосовое сообщение должна использовать HTTPS." }
        if (!isModelInstalled()) downloadModel(DEFAULT_RUSSIAN_MODEL_URL)

        val audioFile = File(appContext.cacheDir, "yagodka-transcribe-" + UUID.randomUUID() + ".ogg")
        val connection = URL(audioUrl).openConnection() as HttpURLConnection
        try {
            connection.connectTimeout = 20_000
            connection.readTimeout = 60_000
            connection.instanceFollowRedirects = true
            connection.connect()
            if (connection.responseCode !in 200..299) {
                throw IOException("Не удалось загрузить голосовое сообщение.")
            }
            connection.inputStream.use { input ->
                FileOutputStream(audioFile).use { output ->
                    val buffer = ByteArray(DEFAULT_BUFFER_SIZE)
                    var total = 0L
                    while (true) {
                        val count = input.read(buffer)
                        if (count < 0) break
                        total += count
                        require(total <= MAX_AUDIO_BYTES) { "Голосовое сообщение превышает допустимый размер." }
                        output.write(buffer, 0, count)
                    }
                }
            }
            transcribeOgg(audioFile)
        } finally {
            connection.disconnect()
            audioFile.delete()
        }
    }

    fun deleteModel(): Boolean {""",
    "Vosk remote OGG transcription"
)
patch(
    transcriber,
    "        private const val MAX_MODEL_BYTES = 180L * 1024L * 1024L",
    """        private const val MAX_MODEL_BYTES = 180L * 1024L * 1024L
        private const val MAX_AUDIO_BYTES = 8L * 1024L * 1024L
        const val DEFAULT_RUSSIAN_MODEL_URL =
            "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip" """.rstrip(),
    "Vosk model URL and audio size limit"
)

const audio = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt"
patch(
    audio,
    "import androidx.compose.material3.Icon",
    "import androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.Icon",
    "transcription dialog import"
)
patch(
    audio,
    "import androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.collectAsState",
    """import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue""",
    "transcription state imports"
)
patch(
    audio,
    "import dev.meloda.fast.messageshistory.voice.YagodkaVoicePlayer",
    "import dev.meloda.fast.messageshistory.voice.YagodkaVoicePlayer\nimport dev.meloda.fast.messageshistory.voice.YagodkaVoskTranscriber",
    "Vosk bubble import"
)
patch(
    audio,
    "import kotlinx.coroutines.delay",
    "import kotlinx.coroutines.delay\nimport kotlinx.coroutines.launch",
    "transcription coroutine import"
)
patch(
    audio,
    """    val context = LocalContext.current
    val playback by YagodkaVoicePlayer.state.collectAsState()""",
    """    val context = LocalContext.current
    val playback by YagodkaVoicePlayer.state.collectAsState()
    val transcriber = remember(context) { YagodkaVoskTranscriber(context) }
    val scope = rememberCoroutineScope()
    var transcript by remember(audioUrl) { mutableStateOf<String?>(null) }
    var isTranscribing by remember(audioUrl) { mutableStateOf(false) }
    var showModelDialog by remember(audioUrl) { mutableStateOf(false) }

    val startTranscription: () -> Unit = {
        scope.launch {
            isTranscribing = true
            transcript = runCatching {
                transcriber.transcribeRemoteOgg(audioUrl)
            }.getOrElse {
                "Не удалось распознать речь. Попробуйте позже."
            }.ifBlank { "Речь не распознана." }
            isTranscribing = false
        }
    }""",
    "transcription bubble state"
)
patch(
    audio,
    """    Box(
        modifier = modifier
            .clip(shape)""",
    """    Column(modifier = modifier) {
    Box(
        modifier = Modifier
            .clip(shape)""",
    "voice bubble transcript layout"
)
patch(
    audio,
    """                    if (isCurrent && isReady) {
                        val nextSpeed = when (playback.speed) {""",
    """                    if (transcript == null) {
                        TextButton(
                            enabled = !isTranscribing,
                            onClick = {
                                if (transcriber.isModelInstalled()) startTranscription()
                                else showModelDialog = true
                            },
                            contentPadding = PaddingValues(horizontal = 5.dp, vertical = 0.dp)
                        ) {
                            Text(
                                if (isTranscribing) "…" else "Текст",
                                style = MaterialTheme.typography.labelSmall
                            )
                        }
                    }
                    if (isCurrent && isReady) {
                        val nextSpeed = when (playback.speed) {""",
    "voice transcription button"
)
patch(
    audio,
    """        }
    }
}

private fun formatAudioTime(milliseconds: Long): String {""",
    """        }
    }
    if (!transcript.isNullOrBlank()) {
        Text(
            text = transcript.orEmpty(),
            modifier = Modifier.padding(top = 5.dp, start = 10.dp, end = 10.dp),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurface
        )
    }
    }

    if (showModelDialog) {
        AlertDialog(
            onDismissRequest = { showModelDialog = false },
            title = { Text("Офлайн-распознавание") },
            text = {
                Text("При первом запуске загрузится русская языковая модель размером около 45 МБ. После загрузки аудио будет распознаваться локально на устройстве.")
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        showModelDialog = false
                        startTranscription()
                    }
                ) {
                    Text("Загрузить и распознать")
                }
            },
            dismissButton = {
                TextButton(onClick = { showModelDialog = false }) {
                    Text("Отмена")
                }
            }
        )
    }
}

private fun formatAudioTime(milliseconds: Long): String {""",
    "voice transcription dialog and result"
)

print("Connected on-demand local Vosk transcription to voice-message bubbles.")
