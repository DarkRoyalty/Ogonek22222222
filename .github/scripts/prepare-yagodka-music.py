#!/usr/bin/env python3
"""Add an original local music queue/player for user-provided permitted media URLs."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

music = root / "app/src/main/kotlin/dev/meloda/fast/yagodka/media/YagodkaMusicCenter.kt"
music.parent.mkdir(parents=True, exist_ok=True)
music.write_text(r'''package dev.meloda.fast.yagodka.media

import android.content.Context
import kotlinx.serialization.Serializable
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.net.URI
import java.util.UUID

@Serializable
data class YagodkaMusicTrack(
    val id: String = UUID.randomUUID().toString(),
    val title: String,
    val url: String,
    val addedAt: Long = System.currentTimeMillis()
)

class YagodkaMusicQueueStore(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences("yagodka_music_queue", Context.MODE_PRIVATE)
    private val json = Json { ignoreUnknownKeys = true }

    fun getAll(): List<YagodkaMusicTrack> {
        val raw = prefs.getString(KEY_QUEUE, null) ?: return emptyList()
        return runCatching { json.decodeFromString<List<YagodkaMusicTrack>>(raw) }.getOrDefault(emptyList())
    }

    @Synchronized
    fun add(title: String, url: String): YagodkaMusicTrack {
        require(title.isNotBlank() && title.length <= 100) { "Укажи название трека." }
        require(isAllowedUrl(url)) { "Нужна прямая ссылка http(s) на доступный аудиофайл." }
        val item = YagodkaMusicTrack(title = title.trim(), url = url.trim())
        prefs.edit().putString(KEY_QUEUE, json.encodeToString((getAll() + item).takeLast(500))).apply()
        return item
    }

    @Synchronized
    fun addLocal(title: String, uri: String): YagodkaMusicTrack {
        require(title.isNotBlank() && title.length <= 100) { "Не удалось определить название аудиофайла." }
        val parsed = runCatching { URI(uri.trim()) }.getOrNull()
        require(parsed?.scheme == "content" && !parsed.rawAuthority.isNullOrBlank()) {
            "Системный выборщик вернул недопустимый URI."
        }
        val item = YagodkaMusicTrack(title = title.trim(), url = uri.trim())
        prefs.edit().putString(KEY_QUEUE, json.encodeToString((getAll() + item).takeLast(500))).apply()
        return item
    }

    @Synchronized
    fun remove(id: String) {
        prefs.edit().putString(KEY_QUEUE, json.encodeToString(getAll().filterNot { it.id == id })).apply()
    }

    @Synchronized
    fun replaceAll(items: List<YagodkaMusicTrack>) {
        val safe = items.filter { it.title.isNotBlank() && isAllowedUrl(it.url) }
            .distinctBy { it.url }.take(500)
        prefs.edit().putString(KEY_QUEUE, json.encodeToString(safe)).apply()
    }

    private fun isAllowedUrl(value: String): Boolean = runCatching {
        val uri = URI(value.trim())
        (uri.scheme in setOf("http", "https") && !uri.host.isNullOrBlank()) ||
            (uri.scheme == "content" && !uri.rawAuthority.isNullOrBlank())
    }.getOrDefault(false)

    companion object { private const val KEY_QUEUE = "queue_v1" }
}
''', encoding="utf-8")

data = root / "app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt"
data_source = data.read_text(encoding="utf-8")
if "import dev.meloda.fast.yagodka.media.YagodkaMusicTrack" not in data_source:
    data_source = data_source.replace("package dev.meloda.fast.yagodka.data\n", "package dev.meloda.fast.yagodka.data\n\nimport dev.meloda.fast.yagodka.media.YagodkaMusicTrack\n", 1)
data.write_text(data_source, encoding="utf-8")
patch("app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt",
'''    val favorites: List<FavoriteLink> = emptyList()
''',
'''    val favorites: List<FavoriteLink> = emptyList(),
    val musicQueue: List<YagodkaMusicTrack> = emptyList()
''')
patch("app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt",
'''        favorites: List<FavoriteLink> = emptyList()
''',
'''        favorites: List<FavoriteLink> = emptyList(),
        musicQueue: List<YagodkaMusicTrack> = emptyList()
''')
patch("app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt",
'''        favorites = favorites.distinctBy { it.url }
''',
'''        favorites = favorites.distinctBy { it.url },
        musicQueue = musicQueue.distinctBy { it.url }
''')
patch("app/src/main/kotlin/dev/meloda/fast/yagodka/data/YagodkaLocalData.kt",
'''                decoded.favorites.any { favorite ->
                    favorite.title.isBlank() || !isSafeWebUrl(favorite.url)
                } ->
                    BackupValidation.Invalid("Backup contains an invalid favorite link")
''',
'''                decoded.favorites.any { favorite ->
                    favorite.title.isBlank() || !isSafeWebUrl(favorite.url)
                } ->
                    BackupValidation.Invalid("Backup contains an invalid favorite link")
                decoded.musicQueue.any { track ->
                    track.title.isBlank() || !isSafeWebUrl(track.url)
                } ->
                    BackupValidation.Invalid("Backup contains an invalid music queue item")
''')
patch("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
'''import dev.meloda.fast.yagodka.data.YagodkaQrCode
''',
'''import dev.meloda.fast.yagodka.data.YagodkaQrCode
import dev.meloda.fast.yagodka.media.YagodkaMusicQueueStore
''')
patch("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
'''    val favoritesStore = remember { YagodkaFavoritesStore(context) }
''',
'''    val favoritesStore = remember { YagodkaFavoritesStore(context) }
    val musicQueueStore = remember { YagodkaMusicQueueStore(context) }
''')
patch("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
'''                conversations = conversationStore.getAll(),
                favorites = favoritesStore.getAll()
''',
'''                conversations = conversationStore.getAll(),
                favorites = favoritesStore.getAll(),
                musicQueue = musicQueueStore.getAll()
''')
patch("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
'''                        favoritesStore.replaceAll(backup.favorites)
                        favorites = favoritesStore.getAll()
''',
'''                        favoritesStore.replaceAll(backup.favorites)
                        musicQueueStore.replaceAll(backup.musicQueue)
                        favorites = favoritesStore.getAll()
''')
screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
# MediaPlayer is imported by the isolated YagodkaMusicCenterScreen.kt generated below.
# The Media Hub no longer needs android.content.Intent for music playback.
# The media-hub generator already selects the Material3-compatible ScrollableTabRow.
# Add the music-player imports without depending on which tab-row symbol it generated.
screen_path = root / screen
screen_source = screen_path.read_text(encoding="utf-8")
if "import androidx.compose.material3.Slider" not in screen_source:
    if "import androidx.compose.material3.ScrollableTabRow\n" not in screen_source:
        raise RuntimeError("Media Hub tab-row import anchor missing")
    screen_source = screen_source.replace(
        "import androidx.compose.material3.ScrollableTabRow\n",
        "import androidx.compose.material3.ScrollableTabRow\n"
        "import androidx.compose.material3.Slider\n"
        "import androidx.compose.material3.OutlinedTextField\n"
        "import androidx.compose.material3.IconButton\n",
        1,
    )
screen_path.write_text(screen_source, encoding="utf-8")
patch(screen, '''import androidx.compose.runtime.Composable
''', '''import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
''')
patch(screen, '''import dev.meloda.fast.network.service.newsfeed.NewsfeedService
''', '''import dev.meloda.fast.network.service.newsfeed.NewsfeedService
import dev.meloda.fast.yagodka.media.YagodkaMusicQueueStore
import dev.meloda.fast.yagodka.media.YagodkaMusicTrack
''')
patch(screen, '''            2 -> MediaUnavailable("Музыка", "Общий каталог аудиозаписей пока не подключён. Доступные аудиовложения можно открывать в материалах конкретной беседы.")
''', '''            2 -> YagodkaMusicCenterScreen()
''')

path = root / screen
src = path.read_text(encoding="utf-8")
if "fun YagodkaMusicCenterScreen()" not in src:
    src += r'''

@Composable
private fun YagodkaMusicCenterScreen() {
    val context = LocalContext.current
    val store = remember { YagodkaMusicQueueStore(context) }
    var queue by remember { mutableStateOf(store.getAll()) }
    var title by remember { mutableStateOf("") }
    var url by remember { mutableStateOf("") }
    var currentId by remember { mutableStateOf<String?>(null) }
    var playing by remember { mutableStateOf(false) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var position by remember { mutableIntStateOf(0) }
    var duration by remember { mutableIntStateOf(0) }
    var shuffleEnabled by remember { mutableStateOf(false) }
    var repeatOneEnabled by remember { mutableStateOf(false) }
    var playbackSpeed by remember { mutableFloatStateOf(1f) }
    val player = remember { mutableStateOf<MediaPlayer?>(null) }

    fun playTrack(track: YagodkaMusicTrack) {
        runCatching { player.value?.release() }
        val next = MediaPlayer()
        player.value = next
        currentId = track.id
        loading = true
        playing = false
        error = null
        position = 0
        duration = 0
        next.setOnPreparedListener { media ->
            loading = false
            duration = media.duration.coerceAtLeast(0)
            runCatching { media.playbackParams = media.playbackParams.setSpeed(playbackSpeed) }
            media.start()
            playing = true
        }
        next.setOnCompletionListener {
            val index = queue.indexOfFirst { it.id == track.id }
            when {
                repeatOneEnabled -> playTrack(track)
                shuffleEnabled -> queue.filterNot { it.id == track.id }.randomOrNull()?.let(::playTrack) ?: run { playing = false }
                index >= 0 && index + 1 < queue.size -> playTrack(queue[index + 1])
                else -> playing = false
            }
        }
        next.setOnErrorListener { media, what, extra ->
            loading = false
            playing = false
            error = "Источник не удалось воспроизвести (код " + what + "/" + extra + "). Проверь прямую ссылку."
            runCatching { media.release() }
            if (player.value === media) player.value = null
            true
        }
        runCatching {
            next.setDataSource(track.url)
            next.prepareAsync()
        }.onFailure {
            loading = false
            playing = false
            error = it.message ?: "Не удалось открыть аудиоисточник."
            runCatching { next.release() }
            if (player.value === next) player.value = null
        }
    }

    DisposableEffect(Unit) {
        onDispose { runCatching { player.value?.release() } }
    }
    LaunchedEffect(playing, currentId) {
        while (playing) {
            runCatching {
                player.value?.let {
                    position = it.currentPosition.coerceAtLeast(0)
                    duration = it.duration.coerceAtLeast(0)
                }
            }
            kotlinx.coroutines.delay(500)
        }
    }

    Column(modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
        ) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT  /  AUDIO", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("Музыкальный центр", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text("Твоя локальная очередь и встроенный плеер для доступных аудиоссылок.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
            }
        }
        OutlinedTextField(value = title, onValueChange = { title = it.take(100) }, modifier = Modifier.fillMaxWidth(), label = { Text("Название трека") }, singleLine = true)
        OutlinedTextField(value = url, onValueChange = { url = it.take(2048) }, modifier = Modifier.fillMaxWidth(), label = { Text("Прямая ссылка http(s) на аудиофайл") }, singleLine = true)
        Button(onClick = {
            runCatching { store.add(title, url) }
                .onSuccess { queue = store.getAll(); title = ""; url = ""; error = null }
                .onFailure { error = it.message ?: "Не удалось добавить трек." }
        }) { Text("Добавить в очередь") }

        val activeTrack = queue.firstOrNull { it.id == currentId }
        if (activeTrack != null) {
            Card(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("СЕЙЧАС В ПЛЕЕРЕ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)
                    Text(activeTrack.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                    Slider(value = position.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()), onValueChange = {
                        position = it.toInt()
                        runCatching { player.value?.seekTo(position) }
                    }, valueRange = 0f..duration.coerceAtLeast(1).toFloat())
                    Text(formatMusicTime(position) + " / " + formatMusicTime(duration), style = MaterialTheme.typography.bodySmall)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(onClick = { shuffleEnabled = !shuffleEnabled }) { Text(if (shuffleEnabled) "✓ Перемешать" else "Перемешать") }
                        OutlinedButton(onClick = { repeatOneEnabled = !repeatOneEnabled }) { Text(if (repeatOneEnabled) "✓ Повтор" else "Повтор") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        listOf(0.75f, 1f, 1.25f, 1.5f, 2f).forEach { speed ->
                            OutlinedButton(onClick = {
                                playbackSpeed = speed
                                runCatching { player.value?.let { it.playbackParams = it.playbackParams.setSpeed(speed) } }
                            }) { Text(if (playbackSpeed == speed) "✓" + speed.toString() + "x" else speed.toString() + "x") }
                        }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(onClick = {
                            val index = queue.indexOfFirst { it.id == currentId }
                            if (index > 0) playTrack(queue[index - 1])
                        }, enabled = queue.indexOfFirst { it.id == currentId } > 0) { Text("Назад") }
                        Button(onClick = {
                            val media = player.value
                            if (media != null) runCatching {
                                if (media.isPlaying) { media.pause(); playing = false }
                                else if (duration > 0) { media.start(); playing = true }
                            } else playTrack(activeTrack)
                        }, enabled = !loading) { Text(if (playing) "Пауза" else if (loading) "Загрузка…" else "Продолжить") }
                        OutlinedButton(onClick = {
                            val index = queue.indexOfFirst { it.id == currentId }
                            if (index >= 0 && index + 1 < queue.size) playTrack(queue[index + 1])
                        }, enabled = queue.indexOfFirst { it.id == currentId } >= 0 && queue.indexOfFirst { it.id == currentId } + 1 < queue.size) { Text("Далее") }
                    }
                }
            }
        }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        Text("Очередь · " + queue.size, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        if (queue.isEmpty()) Text("Очередь пока пуста.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        queue.forEachIndexed { index, track ->
            Row(modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Column(modifier = Modifier.weight(1f)) {
                    Text((index + 1).toString() + ". " + track.title, fontWeight = FontWeight.Medium)
                    Text(if (track.id == currentId) "Выбран" else "Локальная очередь", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                OutlinedButton(onClick = { playTrack(track) }) { Text("Играть") }
                IconButton(onClick = {
                    if (currentId == track.id) {
                        runCatching { player.value?.release() }
                        player.value = null
                        currentId = null
                        playing = false
                    }
                    store.remove(track.id)
                    queue = store.getAll()
                }) { Text("×") }
            }
        }
    }
}

private fun formatMusicTime(milliseconds: Int): String {
    val seconds = milliseconds.coerceAtLeast(0) / 1000
    return "%d:%02d".format(seconds / 60, seconds % 60)
}
'''
    # Keep the substantial Compose player in its own Kotlin file. This prevents
    # the Media Hub screen's nested navigation branches from being affected by
    # player-local declarations and makes compilation boundaries predictable.
    marker = "\n\n@Composable\nprivate fun YagodkaMusicCenterScreen()"
    if marker not in src:
        raise RuntimeError("Media Hub music composable anchor missing")
    media_source, music_body = src.split(marker, 1)
    path.write_text(media_source.rstrip() + "\n", encoding="utf-8")
    music_file = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt"
    music_file.write_text(r'''package dev.meloda.fast.presentation

import android.content.Intent
import android.net.Uri
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.meloda.fast.messageshistory.voice.YagodkaAudioQueueItem
import dev.meloda.fast.messageshistory.voice.YagodkaVoicePlayer
import dev.meloda.fast.yagodka.media.YagodkaMusicQueueStore
import dev.meloda.fast.yagodka.media.YagodkaMusicTrack
import kotlinx.coroutines.delay

@Composable
fun YagodkaMusicCenterScreen() {
    val context = LocalContext.current
    val store = remember { YagodkaMusicQueueStore(context) }
    var queue by remember { mutableStateOf(store.getAll()) }
    var title by remember { mutableStateOf("") }
    var url by remember { mutableStateOf("") }
    var error by remember { mutableStateOf<String?>(null) }
    val playback by YagodkaVoicePlayer.state.collectAsState()
    val currentItem = playback.queue.getOrNull(playback.currentIndex)
    val currentTrack = if (playback.source == "music") {
        queue.firstOrNull { it.id == currentItem?.id || it.url == playback.mediaUrl }
    } else null
    val isMusicPlaying = playback.source == "music" && playback.isPlaying
    val position = playback.positionMs.coerceAtLeast(0L).toInt()
    val duration = playback.durationMs.coerceAtLeast(0L).toInt()
    var shuffleEnabled by remember { mutableStateOf(playback.shuffleEnabled) }
    var repeatOneEnabled by remember { mutableStateOf(playback.repeatOneEnabled) }
    var playbackSpeed by remember { mutableFloatStateOf(playback.speed) }

    fun toAudioItems(): List<YagodkaAudioQueueItem> = queue.map {
        YagodkaAudioQueueItem(id = it.id, title = it.title, uri = it.url)
    }

    fun playTrack(track: YagodkaMusicTrack) {
        val index = queue.indexOfFirst { it.id == track.id }
        if (index >= 0) {
            YagodkaVoicePlayer.playQueue(context, toAudioItems(), index)
            error = null
        }
    }

    val localAudioPicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { selected: Uri? ->
        if (selected != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    selected,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION
                )
                val displayName = context.contentResolver.query(
                    selected, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null
                )?.use { cursor ->
                    if (cursor.moveToFirst()) cursor.getString(0) else null
                }?.substringBeforeLast('.', missingDelimiterValue = selected.lastPathSegment ?: "Аудиофайл")
                    ?.takeIf { it.isNotBlank() } ?: "Локальный аудиофайл"
                store.addLocal(displayName, selected.toString())
            }.onSuccess {
                queue = store.getAll()
                error = null
            }.onFailure {
                error = it.message ?: "Не удалось сохранить доступ к локальному аудиофайлу."
            }
        }
    }

    LaunchedEffect(playback.isPlaying, playback.mediaUrl, playback.source) {
        while (playback.isPlaying && playback.source == "music") {
            YagodkaVoicePlayer.updateCurrentProgress()
            delay(250)
        }
    }
    LaunchedEffect(playback.shuffleEnabled) { shuffleEnabled = playback.shuffleEnabled }
    LaunchedEffect(playback.repeatOneEnabled) { repeatOneEnabled = playback.repeatOneEnabled }
    LaunchedEffect(playback.speed) { playbackSpeed = playback.speed }

    Column(
        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
        ) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT  /  AUDIO", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("Музыкальный центр", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text("Локальная очередь, выбранные аудиофайлы и прямые HTTP(S)-ссылки.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
            }
        }
        OutlinedTextField(value = title, onValueChange = { title = it.take(100) }, modifier = Modifier.fillMaxWidth(), label = { Text("Название трека") }, singleLine = true)
        OutlinedTextField(value = url, onValueChange = { url = it.take(2048) }, modifier = Modifier.fillMaxWidth(), label = { Text("Прямая ссылка http(s) на аудиофайл") }, singleLine = true)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = {
                runCatching { store.add(title, url) }
                    .onSuccess { queue = store.getAll(); title = ""; url = ""; error = null }
                    .onFailure { error = it.message ?: "Не удалось добавить трек." }
            }) { Text("Добавить в очередь") }
            OutlinedButton(onClick = { localAudioPicker.launch(arrayOf("audio/*")) }) {
                Text("Выбрать файл")
            }
        }

        if (currentTrack != null) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("СЕЙЧАС В ПЛЕЕРЕ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)
                    Text(currentTrack.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                    Slider(
                        value = position.toFloat().coerceIn(0f, duration.coerceAtLeast(1).toFloat()),
                        onValueChange = { YagodkaVoicePlayer.seekTo(currentTrack.url, it.toLong()) },
                        valueRange = 0f..duration.coerceAtLeast(1).toFloat()
                    )
                    Text(formatMusicTime(position) + " / " + formatMusicTime(duration), style = MaterialTheme.typography.bodySmall)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(onClick = {
                            shuffleEnabled = !shuffleEnabled
                            YagodkaVoicePlayer.setShuffleEnabled(shuffleEnabled)
                        }) { Text(if (shuffleEnabled) "✓ Перемешать" else "Перемешать") }
                        OutlinedButton(onClick = {
                            repeatOneEnabled = !repeatOneEnabled
                            YagodkaVoicePlayer.setRepeatOneEnabled(repeatOneEnabled)
                        }) { Text(if (repeatOneEnabled) "✓ Повтор" else "Повтор") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                        listOf(0.75f, 1f, 1.25f, 1.5f, 2f).forEach { speed ->
                            OutlinedButton(onClick = {
                                playbackSpeed = speed
                                YagodkaVoicePlayer.setSpeedForCurrent(speed)
                            }) { Text(if (playbackSpeed == speed) "✓" + speed.toString() + "x" else speed.toString() + "x") }
                        }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        OutlinedButton(onClick = { YagodkaVoicePlayer.seekBy(currentTrack.url, -10_000L) }) { Text("−10 сек") }
                        OutlinedButton(onClick = { YagodkaVoicePlayer.stop(currentTrack.url) }) { Text("Стоп") }
                        OutlinedButton(onClick = { YagodkaVoicePlayer.seekBy(currentTrack.url, 10_000L) }) { Text("+10 сек") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(
                            onClick = {
                                val index = queue.indexOfFirst { it.id == currentTrack.id }
                                if (index > 0) playTrack(queue[index - 1])
                            },
                            enabled = queue.indexOfFirst { it.id == currentTrack.id } > 0
                        ) { Text("Назад") }
                        Button(onClick = { YagodkaVoicePlayer.playPause(context) }) {
                            Text(if (isMusicPlaying) "Пауза" else "Продолжить")
                        }
                        OutlinedButton(
                            onClick = {
                                val index = queue.indexOfFirst { it.id == currentTrack.id }
                                if (index >= 0 && index + 1 < queue.size) playTrack(queue[index + 1])
                            },
                            enabled = queue.indexOfFirst { it.id == currentTrack.id } >= 0 &&
                                queue.indexOfFirst { it.id == currentTrack.id } + 1 < queue.size
                        ) { Text("Далее") }
                    }
                }
            }
        }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        if (playback.hasError && playback.source == "music") {
            Text("Не удалось воспроизвести выбранный источник. Проверь доступ к файлу или прямую ссылку.", color = MaterialTheme.colorScheme.error)
        }
        Text("Очередь · " + queue.size, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        if (queue.isEmpty()) Text("Очередь пока пуста.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        queue.forEachIndexed { index, track ->
            Row(
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text((index + 1).toString() + ". " + track.title, fontWeight = FontWeight.Medium)
                    Text(
                        if (track.id == currentTrack?.id) "Выбран" else if (track.url.startsWith("content://")) "Локальный файл" else "HTTP(S)-источник",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                OutlinedButton(onClick = { playTrack(track) }) { Text("Играть") }
                IconButton(onClick = {
                    YagodkaVoicePlayer.removeQueueItem(track.id)
                    store.remove(track.id)
                    queue = store.getAll()
                }) { Text("×") }
            }
        }
    }
}

private fun formatMusicTime(milliseconds: Int): String {
    val seconds = milliseconds.coerceAtLeast(0) / 1000
    return "%d:%02d".format(seconds / 60, seconds % 60)
}
''', encoding="utf-8")

print("Yagodka NEXT Music Center installed as an isolated Compose screen.")
