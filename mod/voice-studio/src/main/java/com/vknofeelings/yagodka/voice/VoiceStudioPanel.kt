package com.vknofeelings.yagodka.voice

import android.Manifest
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.media.MediaMetadataRetriever
import android.media.MediaMuxer
import android.media.MediaPlayer
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.nio.ByteBuffer
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.roundToInt
import kotlin.math.sqrt

// YAGODKA NEXT 2.0 — Voice Studio palette (deep plum-black surfaces, violet accent with glow).
private val PanelBg = Color(0xFF0E0810)
private val CardBg = Color.White.copy(alpha = 0.035f)
private val ChipBg = Color(0xFF241728)
private val Accent = Color(0xFFFF4DB8)
private val AccentSoft = Color(0xFFCA8BFF)
private val TextMain = Color(0xFFFFFFFF)
private val TextMuted = Color(0xFFB8AABF)
private val AccentBrush = Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9)))
private val FlatBrush = Brush.linearGradient(listOf(Color.White.copy(alpha = 0.055f), Color.White.copy(alpha = 0.025f)))

/** Recommended maximum length of one recording; capture stops and saves automatically. */
private const val MAX_RECORD_SECONDS = 180

private data class VoicePreset(val profile: VoiceRecordingProfile, val title: String, val kbps: Int)

private val VoicePresets = listOf(
    VoicePreset(VoiceRecordingProfile.ORIGINAL, "Original", 48),
    VoicePreset(VoiceRecordingProfile.CLEAN, "Clean", 64),
    VoicePreset(VoiceRecordingProfile.STUDIO, "Studio", 128),
)

@Composable
fun VoiceStudioPanel(
    onClose: () -> Unit = {},
    onSendToMessage: ((Long, File) -> Unit)? = null,
    onLoadConversations: suspend () -> List<VoiceStudioConversation> = { emptyList() },
) {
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
    var playbackWaveform by remember { mutableStateOf(emptyList<Float>()) }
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
    var recPaused by remember { mutableStateOf(false) }
    var tab by remember { mutableIntStateOf(0) }
    var searchQuery by remember { mutableStateOf("") }
    var deleteCandidate by remember { mutableStateOf<File?>(null) }
    var sendCandidate by remember { mutableStateOf<File?>(null) }
    var conversations by remember { mutableStateOf<List<VoiceStudioConversation>>(emptyList()) }
    var loadingConversations by remember { mutableStateOf(false) }

    fun refresh() {
        files = folder.listFiles()?.filter { it.isFile && it.extension.lowercase() in setOf("ogg", "m4a") }
            ?.sortedByDescending { it.lastModified() } ?: emptyList()
    }
    fun stopPlayer() {
        runCatching { player?.stop() }
        runCatching { player?.release() }
        player = null; playing = null; prepared = false; paused = false
        position = 0; duration = 0; trimPreview = false
        playbackWaveform = emptyList()
    }
    fun startPlayback(file: File) {
        stopPlayer()
        scope.launch {
            playbackWaveform = withContext(Dispatchers.IO) {
                val sidecar = File(file.parentFile, file.nameWithoutExtension + ".wave")
                runCatching {
                    sidecar.readLines().mapNotNull { it.toFloatOrNull()?.coerceIn(0.04f, 1f) }
                }.getOrDefault(emptyList())
            }
        }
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

    fun finishRecording(note: String? = null) {
        if (!recording || busy) return
        busy = true
        val capturedWaveform = waveform.toList()
        scope.launch {
            val result = withContext(Dispatchers.IO) { runCatching { recorder.stop() } }
            recording = false; recPaused = false; busy = false
            peak = 0; seconds = 0; elapsedDeciseconds = 0
            result.onSuccess { saved ->
                runCatching {
                    withContext(Dispatchers.IO) {
                        File(saved.parentFile, saved.nameWithoutExtension + ".wave")
                            .writeText(capturedWaveform.joinToString("\n") { String.format(Locale.US, "%.4f", it) })
                    }
                }
                refresh()
                status = note ?: "Запись сохранена."
            }.onFailure { status = "Не удалось завершить запись: ${it.message ?: "ошибка"}" }
        }
    }
    fun cancelRecording() {
        if (!recording || busy) return
        busy = true
        scope.launch {
            val result = withContext(Dispatchers.IO) { runCatching { recorder.cancel() } }
            recording = false; recPaused = false; busy = false
            peak = 0; seconds = 0; elapsedDeciseconds = 0
            status = if (result.isSuccess) "Запись отменена." else "Ошибка отмены записи."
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
            result.onSuccess { recording = true; recPaused = false; peak = 0; seconds = 0; elapsedDeciseconds = 0; waveform.clear(); status = "Запись началась." }
                .onFailure { status = "Ошибка записи: ${it.message ?: "микрофон недоступен"}" }
        }
    }
    val importAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch {
            busy = true
            val result = withContext(Dispatchers.IO) {
                runCatching {
                    val mime = context.contentResolver.getType(uri).orEmpty().lowercase(Locale.ROOT)
                    val extension = when {
                        mime.contains("ogg") || mime.contains("opus") -> "ogg"
                        mime.contains("mp4") || mime.contains("m4a") || mime.contains("aac") -> "m4a"
                        else -> error("Поддерживаются только OGG/Opus и M4A.")
                    }
                    val file = File(folder, "import-${System.currentTimeMillis()}.$extension")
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
            result.onSuccess { refresh(); status = "Аудиофайл импортирован." }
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

    LaunchedEffect(recording, recPaused) {
        while (recording && !recPaused) {
            delay(100)
            elapsedDeciseconds++
            seconds = elapsedDeciseconds / 10
            peak = recorder.consumePeakAmplitude()
            waveform.add(sqrt((peak / 32767f).coerceIn(0f, 1f)).coerceIn(0.04f, 1f))
            if (waveform.size > MAX_RECORD_SECONDS * 10) waveform.removeAt(0)
            if (seconds >= MAX_RECORD_SECONDS) {
                finishRecording("Достигнут лимит записи, файл сохранён.")
                break
            }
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

    @Composable
    fun PlayerControls() {
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Slider(
                value = position.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()),
                onValueChange = { seekDragging = true; position = it.toInt() },
                onValueChangeFinished = {
                    runCatching { player?.seekTo(position) }
                    seekDragging = false
                },
                valueRange = 0f..duration.coerceAtLeast(1).toFloat(),
                colors = voiceSliderColors(),
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(timeLabel(position), color = TextMuted, fontSize = 12.sp)
                Text(timeLabel(duration), color = TextMuted, fontSize = 12.sp)
            }
            if (playbackWaveform.isNotEmpty()) {
                WaveformTimeline(
                    levels = playbackWaveform,
                    progress = position.toFloat() / duration.coerceAtLeast(1),
                    selectionStart = trimStart.toFloat() / duration.coerceAtLeast(1),
                    selectionEnd = trimEnd.toFloat() / duration.coerceAtLeast(1),
                    modifier = Modifier.fillMaxWidth().height(54.dp),
                )
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                ChipButton("−10 сек") {
                    val next = (position - 10_000).coerceAtLeast(0)
                    player?.seekTo(next); position = next
                }
                ChipButton("+10 сек") {
                    val next = (position + 10_000).coerceAtMost(duration)
                    player?.seekTo(next); position = next
                }
                ChipButton("Стоп") { stopPlayer(); status = "Плеер остановлен." }
            }
        }
    }

    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(28.dp))
            .background(PanelBg)
            .border(
                1.dp,
                Brush.verticalGradient(listOf(Accent.copy(alpha = 0.6f), Accent.copy(alpha = 0.12f))),
                RoundedCornerShape(28.dp),
            )
            .padding(14.dp)
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            IconButton(onClick = onClose) {
                Text("‹", color = AccentSoft, fontSize = 30.sp, fontWeight = FontWeight.Light)
            }
            VIcon(VIconKind.Mic, Accent, 22.dp)
            Text("Voice Studio", color = TextMain, fontSize = 22.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.weight(1f))
        }

        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            VoiceTab("Запись", VIconKind.Mic, tab == 0, Modifier.weight(1f)) { tab = 0 }
            VoiceTab("Библиотека", VIconKind.List, tab == 1, Modifier.weight(1f)) { tab = 1 }
            VoiceTab("Обработка", VIconKind.Spark, tab == 2, Modifier.weight(1f)) { tab = 2 }
            VoiceTab("Параметры", VIconKind.Spark, tab == 3, Modifier.weight(1f)) { tab = 3 }
        }

        when (tab) {
            0 -> {
                val pulseTransition = rememberInfiniteTransition(label = "voice-recording-pulse")
                val pulseScale by pulseTransition.animateFloat(
                    initialValue = 0.88f,
                    targetValue = 1.08f,
                    animationSpec = infiniteRepeatable(
                        animation = tween(durationMillis = 1100),
                        repeatMode = RepeatMode.Reverse
                    ),
                    label = "voice-recording-pulse-scale"
                )
                Text(
                    buildAnnotatedString {
                        withStyle(SpanStyle(color = TextMain, fontWeight = FontWeight.Bold)) {
                            append("%02d:%02d".format(seconds / 60, seconds % 60))
                        }
                        withStyle(SpanStyle(color = TextMuted)) {
                            append(" / %02d:%02d".format(MAX_RECORD_SECONDS / 60, MAX_RECORD_SECONDS % 60))
                        }
                    },
                    Modifier.fillMaxWidth(),
                    fontSize = 22.sp,
                    textAlign = TextAlign.Center,
                )

                WaveformTimeline(
                    levels = waveform.toList(), progress = 0f,
                    selectionStart = 0f, selectionEnd = 1f,
                    modifier = Modifier.fillMaxWidth().height(72.dp)
                        .clip(RoundedCornerShape(18.dp)).background(CardBg).padding(horizontal = 10.dp, vertical = 7.dp),
                )

                val level = sqrt((peak / 32767f).coerceIn(0f, 1f))
                val filled = if (recording && !recPaused) (level * 20).roundToInt() else 0
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterHorizontally)) {
                    for (i in 0 until 20) {
                        Box(
                            Modifier
                                .width(9.dp)
                                .height(18.dp)
                                .clip(RoundedCornerShape(3.dp))
                                .background(if (i < filled) Accent else ChipBg),
                        )
                    }
                }

                Row(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(CardBg).padding(12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Box(Modifier.size(24.dp).border(1.5.dp, AccentSoft, CircleShape), contentAlignment = Alignment.Center) {
                        Text("i", color = AccentSoft, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                    }
                    Column {
                        Text("Говорите ближе к микрофону", color = TextMain, fontSize = 14.sp)
                        Text("для лучшего качества", color = TextMuted, fontSize = 13.sp)
                    }
                }

                Row(
                    Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(22.dp, Alignment.CenterHorizontally),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    RoundButton(56.dp, "Отмена", FlatBrush, enabled = recording && !busy, onClick = { cancelRecording() }) {
                        VIcon(VIconKind.Close, TextMain, 22.dp)
                    }
                    RoundButton(
                        76.dp,
                        if (!recording) "Начать запись" else if (recPaused) "Продолжить запись" else "Пауза",
                        AccentBrush,
                        enabled = !busy,
                        glow = true,
                        onClick = {
                            when {
                                !recording -> permission.launch(Manifest.permission.RECORD_AUDIO)
                                recPaused -> { recorder.resume(); recPaused = false; status = "Запись продолжена." }
                                else -> { recorder.pause(); recPaused = true; peak = 0; status = "Запись на паузе." }
                            }
                        },
                    ) {
                        VIcon(
                            if (!recording || recPaused) (if (!recording) VIconKind.Mic else VIconKind.Play) else VIconKind.Pause,
                            Color.White,
                            34.dp,
                        )
                    }
                    RoundButton(56.dp, "Завершить", FlatBrush, enabled = recording && !busy, onClick = { finishRecording() }) {
                        VIcon(VIconKind.Stop, TextMain, 22.dp)
                    }
                }

                Row(
                    Modifier.fillMaxWidth().padding(top = 8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("Библиотека записей", color = TextMain, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
                    Spacer(Modifier.weight(1f))
                    Text(
                        "Все записи (${files.size}) ›",
                        color = AccentSoft,
                        fontSize = 12.sp,
                        modifier = Modifier.clickable { tab = 1 }
                    )
                }
                files.firstOrNull()?.let { latest ->
                    val date = SimpleDateFormat("dd.MM.yyyy", Locale.getDefault()).format(Date(latest.lastModified()))
                    Row(
                        Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(CardBg).padding(10.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        RoundButton(44.dp, "Слушать последнюю запись", AccentBrush, onClick = { startPlayback(latest) }) {
                            VIcon(VIconKind.Play, Color.White, 18.dp)
                        }
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(prefs.title(latest.name), color = TextMain, fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Text("${(latest.length() / 1024).coerceAtLeast(1)} КБ · $date",
                                color = TextMuted, fontSize = 11.sp)
                        }
                        TextAction("Обрезать") {
                            if (playing != latest.name) startPlayback(latest)
                            tab = 2
                        }
                    }
                } ?: Text("Записей пока нет", color = TextMuted, fontSize = 13.sp)
            }

            1 -> {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("Библиотека записей", color = TextMain, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
                    Text("Все записи (${files.size})", color = TextMuted, fontSize = 13.sp)
                }
                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it.take(80) },
                    modifier = Modifier.fillMaxWidth(), singleLine = true,
                    placeholder = { Text("Поиск записей", color = TextMuted) },
                    leadingIcon = { Text("⌕", color = AccentSoft, fontSize = 22.sp) },
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedTextColor = TextMain, unfocusedTextColor = TextMain,
                        focusedContainerColor = CardBg, unfocusedContainerColor = CardBg,
                        focusedBorderColor = Accent, unfocusedBorderColor = Color.White.copy(alpha = 0.08f),
                        cursorColor = Accent, focusedPlaceholderColor = TextMuted, unfocusedPlaceholderColor = TextMuted,
                    ),
                    shape = RoundedCornerShape(16.dp),
                )
                ChipButton("Импорт OGG / M4A", enabled = !recording && !busy) {
                    importAudio.launch(arrayOf("audio/ogg", "application/ogg", "audio/mp4", "audio/x-m4a", "audio/aac"))
                }
                val visibleFiles = files.filter { prefs.title(it.name).contains(searchQuery, ignoreCase = true) }
                if (files.isEmpty()) {
                    Text("Здесь появятся ваши записи. Начните запись или импортируйте OGG/Opus или M4A.", color = TextMuted, fontSize = 13.sp)
                } else if (visibleFiles.isEmpty()) {
                    Text("По запросу ничего не найдено.", color = TextMuted, fontSize = 13.sp)
                }
                LazyColumn(Modifier.heightIn(max = 460.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(visibleFiles, key = { it.name }) { file ->
                        val durationMs by produceState<Long?>(null, file.name, file.lastModified()) {
                            value = withContext(Dispatchers.IO) {
                                runCatching {
                                    val retriever = MediaMetadataRetriever()
                                    try {
                                        retriever.setDataSource(file.absolutePath)
                                        retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)?.toLongOrNull()
                                    } finally {
                                        retriever.release()
                                    }
                                }.getOrNull()
                            }
                        }
                        val isCurrent = playing == file.name
                        val date = remember(file.lastModified()) {
                            SimpleDateFormat("dd.MM.yyyy", Locale.getDefault()).format(Date(file.lastModified()))
                        }
                        Column(
                            Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(CardBg).padding(10.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                                RoundButton(
                                    44.dp,
                                    if (isCurrent && !paused) "Пауза" else "Слушать",
                                    AccentBrush,
                                    enabled = !busy,
                                    onClick = {
                                        if (isCurrent && prepared) {
                                            if (paused) { player?.start(); paused = false } else { player?.pause(); paused = true }
                                        } else startPlayback(file)
                                    },
                                ) {
                                    VIcon(if (isCurrent && !paused) VIconKind.Pause else VIconKind.Play, Color.White, 20.dp)
                                }
                                Column(Modifier.weight(1f)) {
                                    Text(
                                        prefs.title(file.name),
                                        color = TextMain,
                                        fontSize = 15.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                    Text(
                                        (durationMs?.let { clock(it.toInt()) } ?: "${(file.length() / 1024).coerceAtLeast(1)} КБ") +
                                            " · " + date + " · " + file.extension.uppercase(),
                                        color = TextMuted,
                                        fontSize = 12.sp,
                                    )
                                }
                                if (isCurrent) Text(if (paused) "Пауза" else "Играет", color = AccentSoft, fontSize = 12.sp)
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                                TextAction("Имя", !busy) { renameFile = file; renameText = prefs.title(file.name) }
                                TextAction("Обрезать", !busy) { if (!isCurrent) startPlayback(file); tab = 2 }
                                if (onSendToMessage != null && file.extension.equals("ogg", ignoreCase = true)) {
                                    TextAction("В сообщение", !busy) {
                                        sendCandidate = file
                                        conversations = emptyList()
                                        loadingConversations = true
                                        scope.launch {
                                            runCatching { onLoadConversations() }
                                                .onSuccess {
                                                    conversations = it
                                                    loadingConversations = false
                                                    if (it.isEmpty()) status = "Диалоги не найдены или хост не предоставил список."
                                                }
                                                .onFailure {
                                                    loadingConversations = false
                                                    status = "Не удалось загрузить диалоги: ${it.message ?: "ошибка"}"
                                                }
                                        }
                                    }
                                }
                                TextAction("Экспорт", !busy) {
                                    exportFile = file
                                    exportAudio.launch(prefs.title(file.name).take(45) + "." + file.extension)
                                }
                                TextAction("Удалить", !busy) { deleteCandidate = file }
                            }
                            if (isCurrent && prepared) PlayerControls()
                        }
                    }
                }
                renameFile?.let { file ->
                    OutlinedTextField(
                        value = renameText,
                        onValueChange = { renameText = it.take(80) },
                        modifier = Modifier.fillMaxWidth(),
                        label = { Text("Название записи") },
                        singleLine = true,
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedTextColor = TextMain,
                            unfocusedTextColor = TextMain,
                            focusedBorderColor = Accent,
                            unfocusedBorderColor = ChipBg,
                            focusedLabelColor = AccentSoft,
                            unfocusedLabelColor = TextMuted,
                            cursorColor = Accent,
                        ),
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        ChipButton("Сохранить") { prefs.rename(file.name, renameText); renameFile = null; refresh(); status = "Название сохранено." }
                        ChipButton("Отмена") { renameFile = null }
                    }
                }
            }

            3 -> {
                Text("Параметры записи", color = TextMain, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                Text("Профиль задаёт базовую обработку; параметры сохраняются на устройстве и применяются к следующим записям.", color = TextMuted, fontSize = 13.sp)
                VoicePresets.forEach { preset ->
                    Row(
                        Modifier.fillMaxWidth()
                            .clip(RoundedCornerShape(14.dp))
                            .background(if (profile == preset.profile) ChipBg else CardBg)
                            .clickable {
                                profile = preset.profile
                                bitrate = preset.kbps
                                prefs.profile = preset.profile
                                prefs.bitrateKbps = preset.kbps
                            }
                            .padding(14.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column {
                            Text(preset.title, color = TextMain, fontWeight = FontWeight.SemiBold)
                            Text("${preset.kbps} кбит/с · ${preset.profile.name}", color = TextMuted, fontSize = 12.sp)
                        }
                        if (profile == preset.profile) Text("✓", color = Accent, fontSize = 20.sp)
                    }
                }
                Text("Битрейт: $bitrate кбит/с", color = TextMain, fontWeight = FontWeight.Medium)
                Slider(
                    value = bitrate.toFloat(),
                    onValueChange = {
                        bitrate = it.toInt().coerceIn(48, 128)
                        prefs.bitrateKbps = bitrate
                    },
                    valueRange = 48f..128f,
                    steps = 9,
                    colors = voiceSliderColors(),
                )
                Text("Обработка сигнала", color = TextMain, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Шумоподавление", color = TextMain)
                        Text("Системный NoiseSuppressor, если доступен", color = TextMuted, fontSize = 11.sp)
                    }
                    Switch(noise, onCheckedChange = { noise = it; prefs.noiseSuppression = it })
                }
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Эхоподавление", color = TextMain)
                        Text("Системный AcousticEchoCanceler", color = TextMuted, fontSize = 11.sp)
                    }
                    Switch(echo, onCheckedChange = { echo = it; prefs.echoCancellation = it })
                }
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Автоусиление", color = TextMain)
                        Text("Системный AutomaticGainControl, если доступен", color = TextMuted, fontSize = 11.sp)
                    }
                    Switch(agc, onCheckedChange = { agc = it; prefs.automaticGainControl = it })
                }
                Text("Эффекты зависят от поддержки Android-устройства. Если системный эффект недоступен, запись продолжится без него.", color = TextMuted, fontSize = 12.sp)
            }

            else -> {
                val current = files.firstOrNull { it.name == playing }
                if (current == null || !prepared) {
                    Text(
                        "Откройте запись в библиотеке и нажмите «Слушать» или «Обрезать» — здесь появятся перемотка и обрезка фрагмента.",
                        color = TextMuted,
                        fontSize = 13.sp,
                    )
                    ChipButton("Перейти в библиотеку") { tab = 1 }
                } else {
                    Text(
                        prefs.title(current.name),
                        color = TextMain,
                        fontSize = 17.sp,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    PlayerControls()
                    Text(
                        buildAnnotatedString {
                            withStyle(SpanStyle(color = TextMain, fontWeight = FontWeight.Bold)) { append(timeLabel(position)) }
                            withStyle(SpanStyle(color = TextMuted)) { append(" / ${timeLabel(duration)}") }
                        },
                        modifier = Modifier.fillMaxWidth(), fontSize = 24.sp, textAlign = TextAlign.Center,
                    )
                    WaveformTimeline(
                        levels = playbackWaveform,
                        progress = position.toFloat() / duration.coerceAtLeast(1),
                        selectionStart = trimStart.toFloat() / duration.coerceAtLeast(1),
                        selectionEnd = trimEnd.toFloat() / duration.coerceAtLeast(1),
                        modifier = Modifier.fillMaxWidth().height(92.dp)
                            .clip(RoundedCornerShape(18.dp)).background(CardBg).padding(10.dp),
                    )
                    Text("Обрезка фрагмента", color = TextMain, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    RangeSlider(
                        value = trimStart.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat())..
                            trimEnd.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()),
                        onValueChange = { range ->
                            trimStart = range.start.toInt()
                            trimEnd = range.endInclusive.toInt()
                            trimPreview = false
                        },
                        valueRange = 0f..duration.coerceAtLeast(1).toFloat(),
                        colors = voiceSliderColors(),
                    )
                    Text(
                        "${timeLabel(trimStart)} — ${timeLabel(trimEnd)} · ${timeLabel((trimEnd - trimStart).coerceAtLeast(0))}",
                        color = TextMuted,
                        fontSize = 12.sp,
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        ChipButton("Прослушать фрагмент", enabled = trimEnd - trimStart >= 500) {
                            runCatching {
                                player?.seekTo(trimStart)
                                player?.start()
                                position = trimStart
                                paused = false
                                trimPreview = true
                            }.onFailure { status = "Не удалось прослушать фрагмент: " + (it.message ?: "ошибка") }
                        }
                        ChipButton(if (busy) "Обработка…" else "Сохранить фрагмент", enabled = !busy && trimEnd - trimStart >= 500) {
                            scope.launch {
                                busy = true
                                val result = withContext(Dispatchers.IO) {
                                    runCatching {
                                        val extension = trimmedAudioExtension(current)
                                        val out = File(folder, "trim-${System.currentTimeMillis()}.$extension")
                                        try {
                                            trimAudio(current, out, trimStart * 1000L, trimEnd * 1000L)
                                            out to extension
                                        } catch (error: Throwable) {
                                            out.delete()
                                            throw error
                                        }
                                    }
                                }
                                busy = false
                                result.onSuccess { (out, extension) ->
                                    refresh()
                                    status = if (extension == "ogg") {
                                        "Фрагмент сохранён как OGG/Opus (без перекодирования)."
                                    } else {
                                        "Фрагмент сохранён как M4A/AAC (без перекодирования)."
                                    }
                                }
                                    .onFailure { status = "Обрезка не выполнена: ${it.message ?: "формат не поддерживается этим Android"}" }
                            }
                        }
                    }
                }
            }
        }

        Text(status, color = TextMuted, fontSize = 12.sp)
        sendCandidate?.let { file ->
            AlertDialog(
                onDismissRequest = { sendCandidate = null },
                title = { Text("Отправить в сообщение", color = TextMain) },
                text = {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Выберите диалог. Исходная запись останется в библиотеке.", color = TextMuted)
                        when {
                            loadingConversations -> CircularProgressIndicator()
                            conversations.isEmpty() -> Text("Диалоги не найдены или не удалось их загрузить.", color = TextMuted)
                            else -> LazyColumn(Modifier.heightIn(max = 340.dp)) {
                                items(conversations, key = { it.id }) { convo ->
                                    TextButton(
                                        modifier = Modifier.fillMaxWidth(),
                                        onClick = {
                                            sendCandidate = null
                                            onSendToMessage?.invoke(convo.id, file)
                                            status = "Открываю выбранный диалог…"
                                        }
                                    ) {
                                        Text(
                                            convo.title?.takeIf { it.isNotBlank() } ?: "Диалог ${convo.id}",
                                            color = TextMain,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                    }
                                }
                            }
                        }
                    }
                },
                confirmButton = {
                    TextButton(onClick = {
                        sendCandidate = null
                        conversations = emptyList()
                    }) { Text("Закрыть", color = Accent) }
                },
                containerColor = Color(0xFF17101C),
                titleContentColor = TextMain, textContentColor = TextMuted,
            )
        }
        deleteCandidate?.let { file ->
            AlertDialog(
                onDismissRequest = { deleteCandidate = null },
                title = { Text("Удалить запись?", color = TextMain) },
                text = { Text("Файл «${prefs.title(file.name)}» будет удалён с устройства.", color = TextMuted) },
                confirmButton = {
                    TextButton(onClick = {
                        deleteCandidate = null
                        if (playing == file.name) stopPlayer()
                        if (file.delete()) { prefs.removeTitle(file.name); refresh(); status = "Запись удалена." }
                        else status = "Не удалось удалить файл."
                    }) { Text("Удалить", color = Accent) }
                },
                dismissButton = { TextButton(onClick = { deleteCandidate = null }) { Text("Отмена", color = TextMuted) } },
                containerColor = Color(0xFF17101C),
                titleContentColor = TextMain, textContentColor = TextMuted,
            )
        }
    }
}

@Composable
private fun WaveformTimeline(
    levels: List<Float>,
    progress: Float,
    selectionStart: Float = 0f,
    selectionEnd: Float = 1f,
    modifier: Modifier = Modifier,
) {
    Canvas(modifier.semantics { contentDescription = "Звуковая дорожка записи" }) {
        if (levels.isEmpty()) return@Canvas
        val count = minOf(levels.size, 96)
        val step = size.width / count
        val barWidth = (step * 0.56f).coerceAtLeast(1.5.dp.toPx())
        val centerY = size.height / 2f
        val playedUntil = progress.coerceIn(0f, 1f)
        val start = selectionStart.coerceIn(0f, 1f)
        val end = selectionEnd.coerceIn(start, 1f)
        for (index in 0 until count) {
            val sourceIndex = if (count == 1) 0 else
                ((index.toFloat() / (count - 1)) * (levels.size - 1)).toInt()
            val amplitude = levels[sourceIndex].coerceIn(0.04f, 1f)
            val barHeight = (size.height * 0.88f * amplitude).coerceAtLeast(3.dp.toPx())
            val fraction = (index + 0.5f) / count
            val inSelection = fraction in start..end
            val color = when {
                fraction <= playedUntil -> AccentSoft
                inSelection -> Accent
                else -> TextMuted.copy(alpha = 0.42f)
            }
            drawRoundRect(
                color = color,
                topLeft = Offset(index * step + (step - barWidth) / 2f, centerY - barHeight / 2f),
                size = Size(barWidth, barHeight),
                cornerRadius = CornerRadius(barWidth / 2f),
            )
        }
    }
}

@Composable
private fun voiceSliderColors() = SliderDefaults.colors(
    thumbColor = AccentSoft,
    activeTrackColor = Accent,
    inactiveTrackColor = ChipBg,
    disabledThumbColor = TextMuted,
    disabledActiveTrackColor = TextMuted,
    disabledInactiveTrackColor = ChipBg,
)

@Composable
private fun VoiceTab(title: String, icon: VIconKind, selected: Boolean, modifier: Modifier, onClick: () -> Unit) {
    Row(
        modifier
            .clip(RoundedCornerShape(14.dp))
            .background(if (selected) AccentBrush else FlatBrush)
            .clickable(onClick = onClick)
            .padding(horizontal = 6.dp, vertical = 11.dp),
        horizontalArrangement = Arrangement.spacedBy(5.dp, Alignment.CenterHorizontally),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        VIcon(icon, if (selected) Color.White else AccentSoft, 15.dp)
        Text(title, color = TextMain, fontSize = 13.sp, maxLines = 1, fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal)
    }
}

@Composable
private fun RoundButton(
    size: Dp,
    description: String,
    brush: Brush,
    enabled: Boolean = true,
    glow: Boolean = false,
    onClick: () -> Unit,
    content: @Composable () -> Unit,
) {
    Box(
        Modifier
            .size(size)
            .shadow(16.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
            .alpha(if (enabled) 1f else 0.4f)
            .then(
                if (glow) Modifier.drawBehind {
                    drawCircle(
                        brush = Brush.radialGradient(
                            listOf(Accent.copy(alpha = 0.5f), Color.Transparent),
                            center = center,
                            radius = this.size.minDimension * 0.9f,
                        ),
                    )
                } else Modifier,
            )
            .clip(CircleShape)
            .background(brush)
            .semantics { contentDescription = description }
            .clickable(enabled = enabled, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) { content() }
}

@Composable
private fun ChipButton(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    Box(
        Modifier
            .alpha(if (enabled) 1f else 0.4f)
            .clip(RoundedCornerShape(12.dp))
            .background(ChipBg)
            .clickable(enabled = enabled, onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 9.dp),
        contentAlignment = Alignment.Center,
    ) { Text(text, color = TextMain, fontSize = 13.sp) }
}

@Composable
private fun TextAction(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    Text(
        text,
        color = AccentSoft,
        fontSize = 13.sp,
        modifier = Modifier
            .alpha(if (enabled) 1f else 0.4f)
            .clickable(enabled = enabled, onClick = onClick)
            .padding(vertical = 4.dp),
    )
}

@Composable
private fun LevelBars(levels: List<Float>, active: Boolean, modifier: Modifier = Modifier) {
    Canvas(modifier) {
        val barsPerSide = 11
        val centerGap = 72.dp.toPx()
        val step = ((this.size.width / 2) - centerGap) / barsPerSide
        val stroke = 3.dp.toPx()
        val cy = this.size.height / 2
        for (i in 0 until barsPerSide) {
            val raw = levels.getOrNull(levels.size - 1 - i) ?: 0f
            val value = if (active) raw.coerceIn(0.07f, 1f) else 0.07f
            val barHeight = this.size.height * 0.85f * value
            val color = AccentSoft.copy(alpha = (1f - i * 0.06f).coerceIn(0.25f, 1f))
            val right = this.size.width / 2 + centerGap + i * step + step / 2
            val left = this.size.width / 2 - centerGap - i * step - step / 2
            drawLine(color, Offset(right, cy - barHeight / 2), Offset(right, cy + barHeight / 2), stroke, StrokeCap.Round)
            drawLine(color, Offset(left, cy - barHeight / 2), Offset(left, cy + barHeight / 2), stroke, StrokeCap.Round)
        }
    }
}

private enum class VIconKind { Mic, Play, Pause, Stop, Close, List, Spark }

/** Dependency-free vector glyphs: avoids pulling in material-icons-extended. */
@Composable
private fun VIcon(kind: VIconKind, color: Color, iconSize: Dp) {
    Canvas(Modifier.size(iconSize)) {
        val w = this.size.width
        val h = this.size.height
        val sw = w * 0.09f
        when (kind) {
            VIconKind.Mic -> {
                drawRoundRect(color, Offset(w * 0.35f, h * 0.08f), Size(w * 0.30f, h * 0.46f), CornerRadius(w * 0.15f))
                drawArc(
                    color = color,
                    startAngle = 0f,
                    sweepAngle = 180f,
                    useCenter = false,
                    topLeft = Offset(w * 0.22f, h * 0.24f),
                    size = Size(w * 0.56f, h * 0.44f),
                    style = Stroke(sw, cap = StrokeCap.Round),
                )
                drawLine(color, Offset(w * 0.5f, h * 0.68f), Offset(w * 0.5f, h * 0.88f), sw, StrokeCap.Round)
                drawLine(color, Offset(w * 0.34f, h * 0.9f), Offset(w * 0.66f, h * 0.9f), sw, StrokeCap.Round)
            }
            VIconKind.Play -> {
                val path = Path().apply {
                    moveTo(w * 0.30f, h * 0.18f)
                    lineTo(w * 0.30f, h * 0.82f)
                    lineTo(w * 0.82f, h * 0.50f)
                    close()
                }
                drawPath(path, color)
            }
            VIconKind.Pause -> {
                drawRoundRect(color, Offset(w * 0.27f, h * 0.20f), Size(w * 0.16f, h * 0.60f), CornerRadius(w * 0.05f))
                drawRoundRect(color, Offset(w * 0.57f, h * 0.20f), Size(w * 0.16f, h * 0.60f), CornerRadius(w * 0.05f))
            }
            VIconKind.Stop -> {
                drawRoundRect(color, Offset(w * 0.22f, h * 0.22f), Size(w * 0.56f, h * 0.56f), CornerRadius(w * 0.1f))
            }
            VIconKind.Close -> {
                drawLine(color, Offset(w * 0.25f, h * 0.25f), Offset(w * 0.75f, h * 0.75f), sw * 1.2f, StrokeCap.Round)
                drawLine(color, Offset(w * 0.75f, h * 0.25f), Offset(w * 0.25f, h * 0.75f), sw * 1.2f, StrokeCap.Round)
            }
            VIconKind.List -> {
                drawLine(color, Offset(w * 0.18f, h * 0.28f), Offset(w * 0.82f, h * 0.28f), sw, StrokeCap.Round)
                drawLine(color, Offset(w * 0.18f, h * 0.50f), Offset(w * 0.82f, h * 0.50f), sw, StrokeCap.Round)
                drawLine(color, Offset(w * 0.18f, h * 0.72f), Offset(w * 0.82f, h * 0.72f), sw, StrokeCap.Round)
            }
            VIconKind.Spark -> {
                val path = Path().apply {
                    moveTo(w * 0.5f, 0f)
                    quadraticBezierTo(w * 0.5f, h * 0.5f, w, h * 0.5f)
                    quadraticBezierTo(w * 0.5f, h * 0.5f, w * 0.5f, h)
                    quadraticBezierTo(w * 0.5f, h * 0.5f, 0f, h * 0.5f)
                    quadraticBezierTo(w * 0.5f, h * 0.5f, w * 0.5f, 0f)
                    close()
                }
                drawPath(path, color)
            }
        }
    }
}

private fun timeLabel(ms: Int): String {
    val total = (ms / 1000).coerceAtLeast(0)
    return "%d:%02d".format(total / 60, total % 60)
}

private fun clock(ms: Int): String {
    val total = (ms / 1000).coerceAtLeast(0)
    return "%02d:%02d".format(total / 60, total % 60)
}

/** Returns the real output container for a no-reencode trim of Opus or AAC. */
private fun trimmedAudioExtension(source: File): String {
    val extractor = MediaExtractor()
    try {
        extractor.setDataSource(source.absolutePath)
        val track = (0 until extractor.trackCount).firstOrNull {
            extractor.getTrackFormat(it).getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true
        } ?: error("В файле не найдена аудиодорожка.")
        return when (extractor.getTrackFormat(track).getString(MediaFormat.KEY_MIME)) {
            "audio/opus" -> "ogg"
            "audio/mp4a-latm" -> "m4a"
            else -> error("Обрезка поддерживает только Opus/OGG и AAC/M4A без перекодирования.")
        }
    } finally {
        extractor.release()
    }
}

/** Remuxes Opus into OGG/Opus or AAC into M4A/AAC; it never mislabels Opus as M4A. */
private fun trimAudio(source: File, destination: File, startUs: Long, endUs: Long) {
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
        val outputFormat = when (mime) {
            "audio/opus" -> {
                check(android.os.Build.VERSION.SDK_INT >= 29) { "Контейнер OGG требует Android 10 или новее." }
                MediaMuxer.OutputFormat.MUXER_OUTPUT_OGG
            }
            "audio/mp4a-latm" -> MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4
            else -> error("Поддерживаются только Opus/OGG и AAC/M4A без перекодирования.")
        }
        muxer = MediaMuxer(destination.absolutePath, outputFormat)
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
        Text(title, color = TextMain, fontSize = 15.sp)
        Switch(
            checked = value,
            onCheckedChange = changed,
            colors = SwitchDefaults.colors(
                checkedThumbColor = Color.White,
                checkedTrackColor = Accent,
                checkedBorderColor = Accent,
                uncheckedThumbColor = TextMuted,
                uncheckedTrackColor = ChipBg,
                uncheckedBorderColor = ChipBg,
            ),
        )
    }
}
