package dev.meloda.yagodka.voice
import android.Manifest
import android.media.MediaPlayer
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File

@Composable
fun VoiceStudioPanel() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val recorder = remember { VoiceRecorder() }
    val prefs = remember { VoiceStudioPreferences(context) }
    val folder = remember { File(context.filesDir, "voice-studio").apply { mkdirs() } }
    var profile by remember { mutableStateOf(prefs.profile) }
    var bitrate by remember { mutableIntStateOf(prefs.bitrateKbps) }
    var noise by remember { mutableStateOf(prefs.noiseSuppression) }
    var echo by remember { mutableStateOf(prefs.echoCancellation) }
    var agc by remember { mutableStateOf(prefs.automaticGainControl) }
    var recording by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    var seconds by remember { mutableIntStateOf(0) }
    var peak by remember { mutableIntStateOf(0) }
    var status by remember { mutableStateOf("Локальная студия. Записи доступны только на этом устройстве.") }
    var files by remember { mutableStateOf(folder.listFiles()?.filter { it.extension == "ogg" }?.sortedByDescending { it.lastModified() } ?: emptyList()) }
    var player by remember { mutableStateOf<MediaPlayer?>(null) }
    var playing by remember { mutableStateOf<String?>(null) }
    var renameFile by remember { mutableStateOf<File?>(null) }
    var renameText by remember { mutableStateOf("") }
    var exportFile by remember { mutableStateOf<File?>(null) }
    fun refresh() { files = folder.listFiles()?.filter { it.isFile && it.extension == "ogg" }?.sortedByDescending { it.lastModified() } ?: emptyList() }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!granted) status = "Для записи необходимо разрешение на микрофон."
        else scope.launch {
            busy = true
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    val file = File(folder, "voice-" + System.currentTimeMillis() + ".ogg")
                    recorder.start(file, profile, VoiceRecordingConfig(profile, bitrate, noise, echo, agc))
                    file
                }
            }
            busy = false
            result.onSuccess { recording = true; seconds = 0; status = "Запись началась." }
                .onFailure { status = "Ошибка записи: " + (it.message ?: "микрофон недоступен") }
        }
    }
    val importAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            busy = true
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    val file = File(folder, "import-" + System.currentTimeMillis() + ".ogg")
                    context.contentResolver.openInputStream(uri)?.use { input -> file.outputStream().use { output -> input.copyTo(output) } }
                        ?: error("Не удалось открыть аудиофайл")
                    file
                }
            }
            busy = false
            result.onSuccess { refresh(); status = "Аудиофайл добавлен." }
                .onFailure { status = "Импорт не выполнен: " + (it.message ?: "ошибка файла") }
        }
    }
    val exportAudio = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("audio/ogg")) { uri ->
        val source = exportFile
        exportFile = null
        if (uri != null && source != null) scope.launch {
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    context.contentResolver.openOutputStream(uri)?.use { out -> source.inputStream().use { it.copyTo(out) } }
                        ?: error("Не удалось создать файл")
                }
            }
            status = if (result.isSuccess) "Экспорт завершён." else "Ошибка экспорта: " + (result.exceptionOrNull()?.message ?: "ошибка")
        }
    }
    LaunchedEffect(recording) {
        while (recording) { delay(1000); seconds++; peak = recorder.maxAmplitude }
    }
    DisposableEffect(Unit) {
        onDispose { if (recorder.isRecording) recorder.cancel(); runCatching { player?.release() } }
    }

    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Voice Studio", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Text("Профили записи · обработка · библиотека аудио", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        Card(shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Профиль", fontWeight = FontWeight.SemiBold)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    VoiceRecordingProfile.entries.forEach { option ->
                        if (profile == option) Surface(shape = RoundedCornerShape(20.dp), color = MaterialTheme.colorScheme.primaryContainer) { Text(label(option), modifier = Modifier.padding(horizontal = 14.dp, vertical = 10.dp), color = MaterialTheme.colorScheme.onPrimaryContainer, fontWeight = FontWeight.SemiBold) }
                        else OutlinedButton(onClick = { profile = option; prefs.profile = option }) { Text(label(option)) }
                    }
                }
                Text("Качество Opus: " + bitrate + " кбит/с")
                Slider(value = bitrate.toFloat(), onValueChange = { bitrate = (it.toInt() / 8 * 8).coerceIn(48, 128) }, onValueChangeFinished = { prefs.bitrateKbps = bitrate }, valueRange = 48f..128f)
                SettingRow("Шумоподавление", noise) { noise = it; prefs.noiseSuppression = it }
                SettingRow("Подавление эха", echo) { echo = it; prefs.echoCancellation = it }
                SettingRow("Автоусиление", agc) { agc = it; prefs.automaticGainControl = it }
            }
        }
        Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(if (recording) "● Запись" else "Новая запись", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                Text("%02d:%02d".format(seconds / 60, seconds % 60), style = MaterialTheme.typography.headlineMedium)
                LinearProgressIndicator(progress = { (peak / 32767f).coerceIn(0f, 1f) }, modifier = Modifier.fillMaxWidth())
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (recording) {
                        Button(enabled = !busy, onClick = {
                            scope.launch {
                                busy = true
                                val result = withContext(Dispatchers.IO) { runCatching { recorder.stop() } }
                                recording = false; busy = false
                                result.onSuccess { refresh(); status = "Запись сохранена в библиотеку." }
                                    .onFailure { status = "Не удалось завершить запись: " + (it.message ?: "ошибка") }
                            }
                        }) { Text("Завершить") }
                        OutlinedButton(enabled = !busy, onClick = {
                            scope.launch { withContext(Dispatchers.IO) { recorder.cancel() }; recording = false; seconds = 0; status = "Запись отменена." }
                        }) { Text("Отмена") }
                    } else Button(enabled = !busy, onClick = {
                        if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) permission.launch(Manifest.permission.RECORD_AUDIO)
                        else permission.launch(Manifest.permission.RECORD_AUDIO)
                    }) { Text(if (busy) "Подготовка…" else "Начать запись") }
                    OutlinedButton(enabled = !recording && !busy, onClick = { importAudio.launch(arrayOf("audio/ogg", "application/ogg")) }) { Text("Импорт") }
                }
            }
        }
        Text("Библиотека · " + files.size, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        if (files.isEmpty()) Text("Сохранённых записей пока нет.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        LazyColumn(Modifier.heightIn(max = 360.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
            items(files, key = { it.name }) { file ->
                Card(shape = RoundedCornerShape(14.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text(prefs.title(file.name), fontWeight = FontWeight.SemiBold)
                        Text((file.length() / 1024).toString() + " КБ · " + file.name, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                            OutlinedButton(onClick = {
                                runCatching { player?.release() }
                                try {
                                    player = MediaPlayer().apply {
                                        setDataSource(file.absolutePath)
                                        setOnPreparedListener { it.start(); playing = file.name }
                                        setOnCompletionListener { playing = null; runCatching { it.release() }; player = null }
                                        prepareAsync()
                                    }
                                    status = "Подготовка воспроизведения…"
                                } catch (error: Throwable) { status = "Ошибка воспроизведения: " + (error.message ?: "ошибка") }
                            }) { Text(if (playing == file.name) "Играет" else "Слушать") }
                            OutlinedButton(onClick = { renameFile = file; renameText = prefs.title(file.name) }) { Text("Имя") }
                            OutlinedButton(onClick = { exportFile = file; exportAudio.launch(prefs.title(file.name).take(50) + ".ogg") }) { Text("Экспорт") }
                            OutlinedButton(onClick = {
                                if (playing == file.name) { runCatching { player?.release() }; player = null; playing = null }
                                file.delete(); prefs.removeTitle(file.name); refresh(); status = "Запись удалена."
                            }) { Text("Удалить") }
                        }
                    }
                }
            }
        }
        renameFile?.let { file ->
            OutlinedTextField(value = renameText, onValueChange = { renameText = it.take(80) }, modifier = Modifier.fillMaxWidth(), label = { Text("Название записи") }, singleLine = true)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { prefs.rename(file.name, renameText); renameFile = null; status = "Название сохранено." }) { Text("Сохранить") }
                OutlinedButton(onClick = { renameFile = null }) { Text("Отмена") }
            }
        }
        Text(status, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun SettingRow(title: String, value: Boolean, changed: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
        Text(title, style = MaterialTheme.typography.bodyMedium)
        Switch(checked = value, onCheckedChange = changed)
    }
}
private fun label(profile: VoiceRecordingProfile) = when (profile) {
    VoiceRecordingProfile.ORIGINAL -> "Оригинал"
    VoiceRecordingProfile.CLEAN -> "Чистый"
    VoiceRecordingProfile.STUDIO -> "Студия"
}