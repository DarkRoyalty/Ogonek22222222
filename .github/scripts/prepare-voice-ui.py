#!/usr/bin/env python3
"""Wire Yagodka Voice Studio into the real conversation composer."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def rep(path: str, old: str, new: str) -> None:
    target = root / path
    content = target.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected one patch anchor, found {count}: {old[:100]!r}")
    target.write_text(content.replace(old, new, 1), encoding="utf-8")

input_bar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
rep(input_bar, "import androidx.compose.animation.togetherWith\n",
    "import androidx.compose.animation.togetherWith\n"
    "import android.Manifest\n"
    "import android.content.pm.PackageManager\n"
    "import android.media.MediaPlayer\n"
    "import android.widget.Toast\n"
    "import androidx.activity.compose.rememberLauncherForActivityResult\n"
    "import androidx.activity.result.contract.ActivityResultContracts\n")
rep(input_bar, "import androidx.compose.material3.Text\n",
    "import androidx.compose.material3.Text\nimport androidx.compose.material3.Button\n")
rep(input_bar, "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.LaunchedEffect\n"
    "import androidx.compose.runtime.DisposableEffect\n"
    "import androidx.compose.runtime.mutableIntStateOf\n")
rep(input_bar, "import androidx.core.view.HapticFeedbackConstantsCompat\n",
    "import androidx.core.view.HapticFeedbackConstantsCompat\nimport androidx.core.content.ContextCompat\n")
rep(input_bar, "import dev.meloda.fast.ui.theme.LocalThemeConfig\n",
    "import dev.meloda.fast.ui.theme.LocalThemeConfig\n"
    "import dev.meloda.yagodka.voice.VoiceRecorder\n"
    "import java.io.File\n"
    "import kotlinx.coroutines.delay\n")
rep(input_bar, "    onActionButtonClicked: () -> Unit = {},\n",
    "    onActionButtonClicked: () -> Unit = {},\n"
    "    onVoiceMessageSend: (File, (Boolean) -> Unit) -> Unit = { _, complete -> complete(false) },\n")
rep(input_bar, "    val theme = LocalThemeConfig.current\n\n    var localMessage by retain(message) {\n",
    """    val theme = LocalThemeConfig.current
    val voiceRecorder = remember { VoiceRecorder() }
    var isVoiceRecording by remember { mutableStateOf(false) }
    var voiceFile by remember { mutableStateOf<File?>(null) }
    var voiceSeconds by remember { mutableIntStateOf(0) }
    var isVoicePlaying by remember { mutableStateOf(false) }
    var isVoiceSending by remember { mutableStateOf(false) }
    var voicePlayer by remember { mutableStateOf<MediaPlayer?>(null) }

    val startVoiceRecording: () -> Unit = {
        val file = File(context.cacheDir, "voice-notes/voice-" + System.currentTimeMillis() + ".ogg")
        try {
            runCatching { voicePlayer?.release() }
            voicePlayer = null
            voiceFile?.delete()
            voiceFile = null
            voiceRecorder.start(file)
            voiceSeconds = 0
            isVoiceRecording = true
        } catch (error: Throwable) {
            Toast.makeText(context, error.message ?: "Не удалось начать запись", Toast.LENGTH_LONG).show()
        }
    }
    val voicePermissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) startVoiceRecording()
        else Toast.makeText(context, "Для записи нужен доступ к микрофону", Toast.LENGTH_LONG).show()
    }

    fun stopVoiceRecording() {
        try {
            voiceFile = voiceRecorder.stop()
        } catch (error: Throwable) {
            Toast.makeText(context, error.message ?: "Не удалось завершить запись", Toast.LENGTH_LONG).show()
        }
        isVoiceRecording = false
    }

    fun toggleVoicePlayback() {
        val file = voiceFile ?: return
        if (isVoicePlaying) {
            voicePlayer?.pause()
            isVoicePlaying = false
            return
        }
        try {
            voicePlayer?.release()
            voicePlayer = MediaPlayer().apply {
                setDataSource(file.absolutePath)
                setOnCompletionListener {
                    isVoicePlaying = false
                    it.release()
                    voicePlayer = null
                }
                prepare()
                start()
            }
            isVoicePlaying = true
        } catch (error: Throwable) {
            isVoicePlaying = false
            Toast.makeText(context, "Не удалось воспроизвести запись", Toast.LENGTH_SHORT).show()
        }
    }

    LaunchedEffect(isVoiceRecording) {
        while (isVoiceRecording) {
            delay(1000)
            voiceSeconds += 1
        }
    }

    DisposableEffect(Unit) {
        onDispose {
            if (isVoiceRecording) voiceRecorder.cancel()
            runCatching { voicePlayer?.release() }
            voiceFile?.delete()
        }
    }

    var localMessage by retain(message) {
""")
rep(input_bar, "    ) {\n        AnimatedVisibility(replyTitle != null) {\n",
    """    ) {
        AnimatedVisibility(isVoiceRecording || voiceFile != null) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 6.dp)
                    .clip(RoundedCornerShape(20.dp))
                    .background(MaterialTheme.colorScheme.surfaceColorAtElevation(8.dp))
                    .padding(12.dp)
            ) {
                Text(
                    text = if (isVoiceRecording) {
                        "● Запись голосового  %02d:%02d".format(voiceSeconds / 60, voiceSeconds % 60)
                    } else {
                        "Голосовое готово к отправке"
                    },
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelLarge
                )
                Spacer(modifier = Modifier.height(8.dp))
                Row(
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    if (isVoiceRecording) {
                        Button(onClick = ::stopVoiceRecording) { Text("Стоп") }
                        Button(onClick = {
                            voiceRecorder.cancel()
                            isVoiceRecording = false
                            voiceFile = null
                            voiceSeconds = 0
                        }) { Text("Отмена") }
                    } else {
                        Button(onClick = ::toggleVoicePlayback) {
                            Text(if (isVoicePlaying) "Пауза" else "Прослушать")
                        }
                        Button(onClick = {
                            runCatching { voicePlayer?.release() }
                            voicePlayer = null
                            isVoicePlaying = false
                            voiceFile?.delete()
                            voiceFile = null
                        }) { Text("Удалить") }
                        Button(
                            enabled = !isVoiceSending,
                            onClick = {
                                val readyFile = voiceFile ?: return@Button
                                if (isVoiceSending) return@Button
                                runCatching { voicePlayer?.release() }
                                voicePlayer = null
                                isVoicePlaying = false
                                isVoiceSending = true
                                onVoiceMessageSend(readyFile) { sent ->
                                    isVoiceSending = false
                                    if (sent) {
                                        voiceFile = null
                                        voiceSeconds = 0
                                    }
                                }
                            }
                        ) { Text(if (isVoiceSending) "Отправка…" else "Отправить") }
                    }
                }
            }
        }
        AnimatedVisibility(replyTitle != null) {
""")
rep(input_bar,
    """                        onClick = {
                            onActionButtonClicked()
                            if (AppSettings.General.enableHaptic && actionMode.isRecord()) {
""",
    """                        onClick = {
                            if (actionMode == ActionMode.RECORD_AUDIO) {
                                if (isVoiceRecording) {
                                    stopVoiceRecording()
                                } else if (voiceFile == null) {
                                    if (ContextCompat.checkSelfPermission(
                                            context,
                                            Manifest.permission.RECORD_AUDIO
                                        ) == PackageManager.PERMISSION_GRANTED
                                    ) {
                                        startVoiceRecording()
                                    } else {
                                        voicePermissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                                    }
                                }
                            } else {
                                onActionButtonClicked()
                            }
                            if (AppSettings.General.enableHaptic && actionMode.isRecord()) {
""")

route = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
rep(route, "        onActionButtonClicked = viewModel::onActionButtonClicked,\n",
    "        onActionButtonClicked = viewModel::onActionButtonClicked,\n"
    "        onVoiceMessageSend = viewModel::sendVoiceMessage,\n")

screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
rep(screen, "import kotlinx.coroutines.launch\n",
    "import kotlinx.coroutines.launch\nimport java.io.File\n")
rep(screen, "    onActionButtonClicked: () -> Unit = {},\n",
    "    onActionButtonClicked: () -> Unit = {},\n"
    "    onVoiceMessageSend: (File, (Boolean) -> Unit) -> Unit = { _, complete -> complete(false) },\n")
rep(screen, "                onActionButtonClicked = onActionButtonClicked,\n",
    "                onActionButtonClicked = onActionButtonClicked,\n"
    "                onVoiceMessageSend = onVoiceMessageSend,\n")

print("Voice Studio is connected to the conversation composer: record, stop, preview, cancel and send.")
