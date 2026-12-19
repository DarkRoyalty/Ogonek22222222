package dev.meloda.yagodka.voice

import android.Manifest
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.media.MediaMuxer
import android.media.MediaPlayer
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.nio.ByteBuffer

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
    var elapsedDeciseconds by remember { mutableIntStateOf(0) }
    var peak by remember { mutableIntStateOf(0) }
    val waveform = remember { mutableStateListOf<Float>() }
    var status by remember { mutableStateOf("Локальная студия. Записи доступны только на этом устройстве.") }
    var files by remember { mutableStateOf(emptyList<File>()) }
    var player by remember { mutableStateOf<MediaPlayer?>(null) }
    var playing by remember { mutableStateOf<String?>(null) }
    var prepared by remember { mutableStateOf(false) }
    var paused by remember { mutableStateOf(false) }
    var position by remember { mutableIntStateOf(0) }
    var duration by remember { mutableIntStateOf(0) }
    var seekDragging by remember { mutableStateOf(false) }
    var trimStart by remember { mutableIntStateOf(0) }
    var trimEnd by remember { mutableIntStateOf(0) }
    var trimPreview by remember { mutableStateOf(false) }
    var renameFile by remember { mutableStateOf<File?>(null) }
    var renameText by remember { mutableStateOf("") }
    var exportFile by remember { mutableStateOf<File?>(null) }

    fun refresh() {
        files = folder.listFiles()?.filter { it.isFile && it.extension.lowercase() in setOf("ogg", "m4a") }
            ?.sortedByDescending { it.lastModified() } ?: emptyList()
    }
    fun stopPlayer() {
        runCatching { player?.stop() }
        runCatching { player?.release() }
        player = null; playing = null; prepared = false; paused = false
        position = 0; duration = 0; trimPreview = false
    }
    fun startPlayback(file: File) {
        stopPlayer()
        try {
            player = MediaPlayer().apply {
                setDataSource(file.absolutePath)
                setOnPreparedListener { media ->
                    prepared = true
                    duration = media.duration.coerceAtLeast(0)
                    position = 0
                    trimStart = 0
                    trimEnd = duration
                    media.start()
                    playing = file.name
                    paused = false
                    status = "Воспроизведение: ${file.name}"
                }
                setOnCompletionListener { stopPlayer(); status = "Воспроизведение завершено." }
                setOnErrorListener { _, what, extra ->
                    stopPlayer()
                    status = "Не удалось воспроизвести файл (код $what/$extra)."
                    true
                }
                prepareAsync()
            }
            status = "Подготовка плеера…"
        } catch (error: Exception) {
            stopPlayer()
            status = "Ошибка воспроизведения: ${error.message ?: "неподдерживаемый формат"}"
        }
    }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!granted) status = "Для записи необходимо разрешение на микрофон."
        else scope.launch {
            busy = true
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    val file = File(folder, "voice-${System.currentTimeMillis()}.ogg")
                    recorder.start(file, profile, VoiceRecordingConfig(profile, bitrate, noise, echo, agc))
                    file
                }
            }
            busy = false
            result.onSuccess { recording = true; seconds = 0; elapsedDeciseconds = 0; waveform.clear(); status = "Запись началась." }
                .onFailure { status = "Ошибка записи: ${it.message ?: "микрофон недоступен"}" }
        }
    }
    val importAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            busy = true
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    val file = File(folder, "import-${System.currentTimeMillis()}.ogg")
                    try {
                        context.contentResolver.openInputStream(uri)?.use { input ->
                            file.outputStream().use { output -> input.copyTo(output) }
                        } ?: error("Не удалось открыть аудиофайл")
                        check(file.length() > 0L) { "Выбранный аудиофайл пуст." }
                        file
                    } catch (error: Throwable) {
                        file.delete()
                        throw error
                    }
                }
            }
            busy = false
            result.onSuccess { refresh(); status = "Файл импортирован. Для импорта используйте OGG/Opus." }
                .onFailure { status = "Импорт не выполнен: ${it.message ?: "ошибка файла"}" }
        }
    }
    val exportAudio = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/octet-stream")) { uri ->
        val source = exportFile
        exportFile = null
        if (uri != null && source != null) scope.launch {
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    context.contentResolver.openOutputStream(uri)?.use { out ->
                        source.inputStream().use { it.copyTo(out) }
                    } ?: error("Не удалось создать файл")
                }
            }
            status = if (result.isSuccess) "Экспорт завершён." else "Ошибка экспорта: ${result.exceptionOrNull()?.message ?: "ошибка"}"
        }
    }

    LaunchedEffect(recording) {
        while (recording) {
            delay(100)
            elapsedDeciseconds++
            seconds = elapsedDeciseconds / 10
            peak = recorder.consumePeakAmplitude()
            waveform.add((peak / 32767f).coerceIn(0.04f, 1f))
            if (waveform.size > 48) waveform.removeAt(0)
        }
    }
    LaunchedEffect(prepared, playing, paused, seekDragging, trimPreview, trimEnd) {
        while (prepared && playing != null && !paused && !seekDragging) {
            player?.let { runCatching { position = it.currentPosition.coerceIn(0, duration.coerceAtLeast(0)) } }
            if (trimPreview && position >= trimEnd) {
                player?.pause()
                paused = true
                position = trimEnd
                trimPreview = false
            }
            delay(180)
        }
    }
    DisposableEffect(Unit) {
        refresh()
        onDispose {
            if (recorder.isRecording) recorder.cancel()
            runCatching { player?.release() }
        }
    }

    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Voice Studio", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Text("Запись · обработка · аудиоплеер · локальная библиотека",
            color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)

        Card(shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text("Профиль записи", fontWeight = FontWeight.SemiBold)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    VoiceRecordingProfile.entries.forEach { option ->
                        if (profile == option) {
                            Surface(shape = RoundedCornerShape(20.dp), color = MaterialTheme.colorScheme.primaryContainer) {
                                Text(label(option), Modifier.padding(horizontal = 13.dp, vertical = 10.dp),
                                    color = MaterialTheme.colorScheme.onPrimaryContainer, fontWeight = FontWeight.SemiBold)
                            }
                        } else OutlinedButton(onClick = { profile = option; prefs.profile = option }, contentPadding = PaddingValues(horizontal = 12.dp)) { Text(label(option)) }
                    }
                }
                Text("Качество Opus: $bitrate кбит/с")
                Slider(value = bitrate.toFloat(), onValueChange = { bitrate = (it.toInt() / 8 * 8).coerceIn(48, 128) },
                    onValueChangeFinished = { prefs.bitrateKbps = bitrate }, valueRange = 48f..128f)
                SettingRow("Шумоподавление", noise) { noise = it; prefs.noiseSuppression = it }
                SettingRow("Подавление эха", echo) { echo = it; prefs.echoCancellation = it }
                SettingRow("Автоусиление", agc) { agc = it; prefs.automaticGainControl = it }
            }
        }

        Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
            Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                Text(if (recording) "● Идёт запись" else "Новая запись", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                Text("%02d:%02d".format(seconds / 60, seconds % 60), style = MaterialTheme.typography.headlineMedium)
                WaveformView(waveform.toList(), Modifier.fillMaxWidth().height(54.dp))
                Text("Уровень микрофона", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                LinearProgressIndicator(progress = { (peak / 32767f).coerceIn(0f, 1f) }, Modifier.fillMaxWidth())
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (recording) {
                        Button(enabled = !busy, onClick = {
                            scope.launch {
                                busy = true
                                val result = withContext(Dispatchers.IO) { runCatching { recorder.stop() } }
                                recording = false; busy = false
                                result.onSuccess { refresh(); status = "Запись сохранена." }
                                    .onFailure { status = "Не удалось завершить запись: ${it.message ?: "ошибка"}" }
                            }
                        }) { Text("Завершить") }
                        OutlinedButton(enabled = !busy, onClick = {
                            scope.launch {
                                busy = true
                                val result = withContext(Dispatchers.IO) { runCatching { recorder.cancel() } }
                                recording = false; busy = false; seconds = 0
                                status = if (result.isSuccess) "Запись отменена." else "Ошибка отмены записи."
                            }
                        }) { Text("Отмена") }
                    } else Button(enabled = !busy, onClick = {
                        permission.launch(Manifest.permission.RECORD_AUDIO)
                    }) { Text(if (busy) "Подготовка…" else "Начать запись") }
                    OutlinedButton(enabled = !recording && !busy, onClick = {
                        importAudio.launch(arrayOf("audio/ogg", "application/ogg"))
                    }) { Text("Импорт OGG") }
                }
            }
        }

        Text("Библиотека · ${files.size}", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        if (files.isEmpty()) {
            Text("Здесь появятся ваши записи. Начните запись или импортируйте OGG/Opus.",
                color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        }
        LazyColumn(Modifier.heightIn(max = 390.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(files, key = { it.name }) { file ->
                Card(shape = RoundedCornerShape(15.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.padding(11.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Column(Modifier.weight(1f)) {
                                Text(prefs.title(file.name), fontWeight = FontWeight.SemiBold)
                                Text("${file.extension.uppercase()} · ${(file.length() / 1024).coerceAtLeast(1)} КБ",
                                    style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                            if (playing == file.name) Text(if (paused) "Пауза" else "Играет", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelMedium)
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                            Button(enabled = !busy, onClick = {
                                if (playing == file.name && prepared) {
                                    if (paused) { player?.start(); paused = false } else { player?.pause(); paused = true }
                                } else startPlayback(file)
                            }, contentPadding = PaddingValues(horizontal = 12.dp)) {
                                Text(if (playing == file.name && !paused) "Пауза" else if (playing == file.name) "Продолжить" else "Слушать")
                            }
                            OutlinedButton(enabled = !busy, onClick = { renameFile = file; renameText = prefs.title(file.name) }, contentPadding = PaddingValues(horizontal = 10.dp)) { Text("Имя") }
                            OutlinedButton(enabled = !busy, onClick = { exportFile = file; exportAudio.launch(prefs.title(file.name).take(45) + "." + file.extension) },
                                contentPadding = PaddingValues(horizontal = 10.dp)) { Text("Экспорт") }
                            OutlinedButton(enabled = !busy, onClick = {
                                if (playing == file.name) stopPlayer()
                                if (file.delete()) { prefs.removeTitle(file.name); refresh(); status = "Запись удалена." }
                                else status = "Не удалось удалить файл."
                            }, contentPadding = PaddingValues(horizontal = 10.dp)) { Text("Удалить") }
                        }
                        if (playing == file.name && prepared) {
                            Slider(value = position.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()),
                                onValueChange = { seekDragging = true; position = it.toInt() },
                                onValueChangeFinished = {
                                    runCatching { player?.seekTo(position) }
                                    seekDragging = false
                                }, valueRange = 0f..duration.coerceAtLeast(1).toFloat())
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text(timeLabel(position), style = MaterialTheme.typography.labelSmall)
                                Text(timeLabel(duration), style = MaterialTheme.typography.labelSmall)
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                OutlinedButton(onClick = {
                                    val next = (position - 10_000).coerceAtLeast(0)
                                    player?.seekTo(next); position = next
                                }) { Text("−10 сек") }
                                OutlinedButton(onClick = {
                                    val next = (position + 10_000).coerceAtMost(duration)
                                    player?.seekTo(next); position = next
                                }) { Text("+10 сек") }
                                OutlinedButton(onClick = { stopPlayer(); status = "Плеер остановлен." }) { Text("Стоп") }
                            }
                            Text("Обрезка фрагмента", fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.labelLarge)
                            RangeSlider(
                                value = trimStart.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat())..trimEnd.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()),
                                onValueChange = { range ->
                                    trimStart = range.start.toInt()
                                    trimEnd = range.endInclusive.toInt()
                                    trimPreview = false
                                },
                                valueRange = 0f..duration.coerceAtLeast(1).toFloat(),
                            )
                            Text("${timeLabel(trimStart)} — ${timeLabel(trimEnd)} · ${timeLabel((trimEnd - trimStart).coerceAtLeast(0))}",
                                style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                OutlinedButton(enabled = trimEnd - trimStart >= 500, onClick = {
                                    runCatching {
                                        player?.seekTo(trimStart)
                                        player?.start()
                                        position = trimStart
                                        paused = false
                                        trimPreview = true
                                    }.onFailure { status = "Не удалось прослушать фрагмент: " + (it.message ?: "ошибка") }
                                }) { Text("Прослушать фрагмент") }
                            OutlinedButton(enabled = !busy && trimEnd - trimStart >= 500, onClick = {
                                scope.launch {
                                    busy = true
                                    val out = File(folder, "trim-${System.currentTimeMillis()}.m4a")
                                    val result = withContext(Dispatchers.IO) {
                                        runCatching { trimToM4a(file, out, trimStart * 1000L, trimEnd * 1000L) }
                                    }
                                    busy = false
                                    result.onSuccess { refresh(); status = "Фрагмент сохранён отдельно в формате M4A." }
                                        .onFailure { out.delete(); status = "Обрезка не выполнена: ${it.message ?: "формат не поддерживается этим Android"}" }
                                }
                            }) { Text(if (busy) "Обработка…" else "Сохранить фрагмент") }
                            }
                        }
                    }
                }
            }
        }
        renameFile?.let { file ->
            OutlinedTextField(value = renameText, onValueChange = { renameText = it.take(80) },
                modifier = Modifier.fillMaxWidth(), label = { Text("Название записи") }, singleLine = true)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { prefs.rename(file.name, renameText); renameFile = null; refresh(); status = "Название сохранено." }) { Text("Сохранить") }
                OutlinedButton(onClick = { renameFile = null }) { Text("Отмена") }
            }
        }
        Text(status, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun WaveformView(levels: List<Float>, modifier: Modifier = Modifier) {
    val barColor = MaterialTheme.colorScheme.primary
    val trackColor = MaterialTheme.colorScheme.outlineVariant
    Canvas(modifier.background(MaterialTheme.colorScheme.surface.copy(alpha = 0.35f), RoundedCornerShape(10.dp))) {
        val count = 48
        val gap = 3.dp.toPx()
        val barWidth = ((size.width - gap * (count - 1)) / count).coerceAtLeast(1f)
        for (i in 0 until count) {
            val value = levels.getOrNull(i - (count - levels.size)) ?: 0.045f
            val h = (size.height * value.coerceIn(0.045f, 1f)).coerceAtLeast(3.dp.toPx())
            val x = i * (barWidth + gap)
            drawLine(trackColor.copy(alpha = 0.22f), Offset(x + barWidth / 2, size.height / 2 - 2.dp.toPx()),
                Offset(x + barWidth / 2, size.height / 2 + 2.dp.toPx()), strokeWidth = barWidth)
            drawLine(barColor, Offset(x + barWidth / 2, (size.height - h) / 2),
                Offset(x + barWidth / 2, (size.height + h) / 2), strokeWidth = barWidth,
                cap = androidx.compose.ui.graphics.StrokeCap.Round)
        }
    }
}

private fun timeLabel(ms: Int): String {
    val total = (ms / 1000).coerceAtLeast(0)
    return "%d:%02d".format(total / 60, total % 60)
}

/** Remuxes the selected audio interval into a standalone M4A file without re-encoding. */
private fun trimToM4a(source: File, destination: File, startUs: Long, endUs: Long) {
    require(startUs >= 0 && endUs > startUs) { "Некорректный диапазон обрезки." }
    val extractor = MediaExtractor()
    var muxer: MediaMuxer? = null
    try {
        extractor.setDataSource(source.absolutePath)
        val track = (0 until extractor.trackCount).firstOrNull {
            extractor.getTrackFormat(it).getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true
        } ?: error("В файле не найдена аудиодорожка.")
        extractor.selectTrack(track)
        val inputFormat = extractor.getTrackFormat(track)
        val mime = inputFormat.getString(MediaFormat.KEY_MIME) ?: error("Неизвестный аудиокодек.")
        require(mime == "audio/opus" || mime.startsWith("audio/")) { "Формат аудио не поддерживается." }
        muxer = MediaMuxer(destination.absolutePath, MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4)
        val outputTrack = muxer.addTrack(inputFormat)
        muxer.start()
        extractor.seekTo(startUs, MediaExtractor.SEEK_TO_PREVIOUS_SYNC)
        val maxInputSize = runCatching { inputFormat.getInteger(MediaFormat.KEY_MAX_INPUT_SIZE) }.getOrDefault(256 * 1024).coerceIn(256 * 1024, 2 * 1024 * 1024)
        val buffer = ByteBuffer.allocate(maxInputSize)
        val info = MediaCodec.BufferInfo()
        var written = 0
        while (true) {
            buffer.clear()
            val size = extractor.readSampleData(buffer, 0)
            if (size < 0) break
            val sampleTime = extractor.sampleTime
            if (sampleTime >= endUs) break
            if (sampleTime >= startUs) {
                info.set(0, size, sampleTime - startUs, extractor.sampleFlags)
                muxer.writeSampleData(outputTrack, buffer, info)
                written++
            }
            if (!extractor.advance()) break
        }
        check(written > 0) { "В выбранном диапазоне нет аудиоданных." }
        muxer.stop()
    } finally {
        runCatching { muxer?.release() }
        extractor.release()
    }
    check(destination.exists() && destination.length() > 0) { "Не удалось создать фрагмент." }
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
