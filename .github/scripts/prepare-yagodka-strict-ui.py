#!/usr/bin/env python3
"""Apply the complete strict Yagodka NEXT screen composition pass."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# 1. Profile: full branded composition, while showing only fields returned by VK.
profile = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile.write_text(r'''package dev.meloda.fast.profile.presentation

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import dev.meloda.fast.profile.model.ProfileScreenState
import dev.meloda.fast.ui.R

@Composable
fun ProfileRoute(
    screenState: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onPhotoClicked: (url: String) -> Unit,
) {
    ProfileScreen(
        screenState = screenState,
        onSettingsButtonClicked = onSettingsButtonClicked,
        onPhotoClicked = onPhotoClicked
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {}
) {
    val context = LocalContext.current
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(
                title = {
                    Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {
                        Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text("Профиль VK", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                },
                actions = {
                    IconButton(onClick = onSettingsButtonClicked) {
                        Icon(
                            painter = painterResource(R.drawable.ic_settings_round_24),
                            contentDescription = "Настройки"
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.background,
                    titleContentColor = MaterialTheme.colorScheme.onBackground,
                    actionIconContentColor = MaterialTheme.colorScheme.primary
                )
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier.fillMaxWidth(),
            contentPadding = PaddingValues(
                start = 18.dp,
                top = padding.calculateTopPadding() + 12.dp,
                end = 18.dp,
                bottom = padding.calculateBottomPadding() + 24.dp
            ),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(156.dp)
                        .clip(RoundedCornerShape(26.dp))
                        .background(
                            Brush.linearGradient(
                                listOf(
                                    Color(0xFF4B233D),
                                    Color(0xFF8C3E61),
                                    Color(0xFF301D38)
                                )
                            )
                        )
                ) {
                    Column(
                        modifier = Modifier.align(Alignment.BottomStart).padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text(
                            "YAGODKA NEXT",
                            color = Color(0xFFFFC2D5),
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.ExtraBold
                        )
                        Text(
                            "ТВОЯ СТРАНИЦА",
                            color = Color.White,
                            style = MaterialTheme.typography.headlineSmall,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }
            }

            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(15.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    AsyncImage(
                        model = screenState.avatarUrl,
                        contentDescription = "Аватар профиля",
                        modifier = Modifier
                            .size(94.dp)
                            .clip(CircleShape)
                            .clickable(enabled = !screenState.avatarUrl.isNullOrBlank()) {
                                onPhotoClicked(screenState.avatarUrl.orEmpty())
                            },
                        contentScale = ContentScale.Crop,
                        placeholder = painterResource(R.drawable.ic_account_circle_fill_round_24)
                    )
                    Column(
                        modifier = Modifier.weight(1f),
                        verticalArrangement = Arrangement.spacedBy(5.dp)
                    ) {
                        Text(
                            screenState.fullName?.takeIf { it.isNotBlank() } ?: "Профиль VK",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis
                        )
                        screenState.onlineLabel?.let { label ->
                            Surface(
                                shape = CircleShape,
                                color = MaterialTheme.colorScheme.primaryContainer
                            ) {
                                Text(
                                    label,
                                    modifier = Modifier.padding(horizontal = 11.dp, vertical = 5.dp),
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    style = MaterialTheme.typography.labelMedium
                                )
                            }
                        }
                    }
                }
            }

            if (screenState.isLoading && screenState.fullName == null) {
                item {
                    Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator()
                    }
                }
            }

            item {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(22.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            "ИНФОРМАЦИЯ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.Bold
                        )
                        screenState.userId?.let { ProfileInfoRow("VK ID", it.toString()) }
                        screenState.onlineLabel?.let { ProfileInfoRow("Статус", it) }
                        screenState.birthday?.takeIf { it.isNotBlank() }?.let { ProfileInfoRow("День рождения", it) }
                        if (screenState.userId == null && screenState.onlineLabel == null && screenState.birthday.isNullOrBlank()) {
                            Text(
                                "Дополнительные сведения не предоставлены VK для этого профиля.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                    }
                }
            }

            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Button(
                        modifier = Modifier.weight(1f),
                        onClick = onSettingsButtonClicked,
                        shape = RoundedCornerShape(16.dp)
                    ) { Text("Настройки") }
                    OutlinedButton(
                        modifier = Modifier.weight(1f),
                        enabled = screenState.userId != null,
                        onClick = {
                            screenState.userId?.let { id ->
                                context.startActivity(
                                    Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/id" + id))
                                )
                            }
                        },
                        shape = RoundedCornerShape(16.dp)
                    ) { Text("Открыть VK") }
                }
            }

            item {
                Text(
                    "Данные профиля загружаются из подключённого аккаунта. Недоступные VK сведения не подменяются демонстрационными значениями.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
    }
}

@Composable
private fun ProfileInfoRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
        Text(value, color = MaterialTheme.colorScheme.onSurface, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
    }
}
''', encoding="utf-8")

# 2. Friends: show real list and online totals before the list.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends
friends_text = friends_path.read_text(encoding="utf-8")
for imp in [
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.layout.Row\n",
    "import androidx.compose.material3.Surface\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
]:
    if imp.strip() not in friends_text:
        friends_text = friends_text.replace("import androidx.compose.foundation.layout.Column\n", "import androidx.compose.foundation.layout.Column\n" + imp, 1)
anchor = '''                Text(
                    text = "Люди, с которыми ты на связи",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            Spacer(modifier = Modifier.height(8.dp))
'''
replacement = anchor + '''            Surface(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp),
                shape = RoundedCornerShape(18.dp),
                color = MaterialTheme.colorScheme.surfaceVariant
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 13.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(uiFriends.toList().size.toString(), style = MaterialTheme.typography.titleLarge, fontWeight = androidx.compose.ui.text.font.FontWeight.Bold)
                        Text("ДРУЗЕЙ", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp), horizontalAlignment = Alignment.End) {
                        Text(uiFriends.toList().count { it.onlineStatus.isOnline() }.toString(), style = MaterialTheme.typography.titleLarge, fontWeight = androidx.compose.ui.text.font.FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                        Text("СЕЙЧАС В СЕТИ", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
'''
if friends_text.count(anchor) != 1:
    raise RuntimeError("Friends header anchor missing or ambiguous")
friends_path.write_text(friends_text.replace(anchor, replacement, 1), encoding="utf-8")

# 3. Settings: add the strict-template intro above the existing live search.
settings = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
patch(
    settings,
'''                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                OutlinedTextField(
''',
'''                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                Text(
                    "ПЕРСОНАЛИЗАЦИЯ",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Собери интерфейс под себя",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
                Text(
                    "Внешний вид, поведение, приватность и инструменты Ягодки.",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
                OutlinedTextField(
'''
)

# 4. Media Hub: a clearer catalog header and honest category states.
media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
patch(
    media,
'''            Text("Медиатека", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
            Text("Твои фотографии и видеозаписи VK в одном месте.", color = MaterialTheme.colorScheme.onSurfaceVariant)
''',
'''            Text("ТВОЯ БИБЛИОТЕКА", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
            Text("Медиатека", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
            Text("Фото, видео, музыка и документы в едином пространстве. Показываем только материалы, доступные подключённому аккаунту.", color = MaterialTheme.colorScheme.onSurfaceVariant)
'''
)

# 5. Systems Hub: visually group the utility destination without changing its actions.
hub = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
patch(
    hub,
'''                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Инструменты", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Медиатека, защита данных и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
''',
'''                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Центр управления", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Резервные копии, приватность, избранное, QR и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
'''
)

print("YAGODKA NEXT strict UI composition applied: profile, friends, settings, media and systems hub.")


# 6. Dedicated Voice Studio destination inside Media Hub.
voice_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt"
voice_screen.write_text(r'''package dev.meloda.fast.presentation

import android.Manifest
import android.content.pm.PackageManager
import android.media.MediaPlayer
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
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import dev.meloda.fast.datastore.AppSettings
import dev.meloda.yagodka.voice.VoiceRecorder
import kotlinx.coroutines.delay
import java.io.File

@Composable
fun YagodkaVoiceStudioScreen() {
    val context = LocalContext.current
    val recorder = remember { VoiceRecorder() }
    var recordingFile by remember { mutableStateOf<File?>(null) }
    var recording by remember { mutableStateOf(false) }
    var elapsedMillis by remember { mutableIntStateOf(0) }
    var amplitude by remember { mutableIntStateOf(0) }
    var status by remember { mutableStateOf("Запиши голосовую заметку или проверь качество микрофона.") }
    var previewPlayer by remember { mutableStateOf<MediaPlayer?>(null) }

    val startCapture: () -> Unit = {
        runCatching {
            previewPlayer?.release()
            previewPlayer = null
            val output = File(context.cacheDir, "yagodka-voice-" + System.currentTimeMillis() + ".ogg")
            recorder.start(output)
            recordingFile = output
            elapsedMillis = 0
            amplitude = 0
            recording = true
            status = "Идёт запись. Микрофон активен только после твоего разрешения."
        }.onFailure {
            recording = false
            status = it.message ?: "Не удалось начать запись."
        }
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) startCapture()
        else status = "Разрешение на микрофон не выдано. Запись не начата."
    }

    val exportLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument("audio/ogg")
    ) { uri ->
        val source = recordingFile
        if (uri == null || source == null) {
            status = "Экспорт отменён."
        } else {
            runCatching {
                context.contentResolver.openOutputStream(uri)?.use { output ->
                    source.inputStream().use { input -> input.copyTo(output) }
                } ?: error("Не удалось открыть файл для экспорта.")
            }.onSuccess {
                status = "Готово: OGG-файл сохранён."
            }.onFailure {
                status = it.message ?: "Не удалось сохранить запись."
            }
        }
    }

    LaunchedEffect(recording) {
        while (recording) {
            delay(250)
            elapsedMillis += 250
            amplitude = recorder.maxAmplitude
            if (!recorder.isRecording) {
                recording = false
                status = "Запись остановлена из-за ошибки микрофона. Попробуй ещё раз."
            }
        }
    }

    DisposableEffect(recorder) {
        onDispose {
            runCatching { recorder.cancel() }
            runCatching { previewPlayer?.release() }
            previewPlayer = null
        }
    }

    val profileName = when (AppSettings.Voice.profileId) {
        0 -> "Original"
        1 -> "Clean"
        else -> "Studio"
    }

    Column(
        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("VOICE STUDIO", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
        Text("Студия голоса", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        Text(
            "Запись AudioRecord → обработка PCM → кодирование Opus. Запись остаётся локальной, пока ты сам не экспортируешь файл.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            style = MaterialTheme.typography.bodyMedium
        )

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
        ) {
            Column(
                modifier = Modifier.padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(9.dp)
            ) {
                Text("ТЕКУЩИЙ ПРОФИЛЬ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                Text(profileName, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                Text("Opus · " + AppSettings.Voice.bitrateKbps + " кбит/с · 48 кГц · моно", color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text("Шумоподавление: " + if (AppSettings.Voice.noiseSuppression) "включено" else "выключено", style = MaterialTheme.typography.bodySmall)
                Text("Подавление эха: " + if (AppSettings.Voice.echoCancellation) "включено" else "выключено", style = MaterialTheme.typography.bodySmall)
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
        ) {
            Column(
                modifier = Modifier.padding(18.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text(if (recording) "ЗАПИСЬ ИДЁТ" else "ЗАПИСЬ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                Text("%d:%02d".format(elapsedMillis / 60000, (elapsedMillis / 1000) % 60), style = MaterialTheme.typography.displaySmall, fontWeight = FontWeight.Bold)
                Text("Уровень сигнала: " + amplitude, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (recording) {
                        Button(onClick = {
                            runCatching {
                                recordingFile = recorder.stop()
                                recording = false
                                status = "Запись готова к прослушиванию и экспорту."
                            }.onFailure {
                                recording = false
                                status = it.message ?: "Не удалось завершить запись."
                            }
                        }, modifier = Modifier.weight(1f)) { Text("Завершить") }
                        OutlinedButton(onClick = {
                            recorder.cancel()
                            recording = false
                            recordingFile = null
                            elapsedMillis = 0
                            status = "Запись отменена и временный файл удалён."
                        }, modifier = Modifier.weight(1f)) { Text("Отмена") }
                    } else {
                        Button(
                            onClick = {
                                if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                                    startCapture()
                                } else {
                                    permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                                }
                            },
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("Начать запись") }
                    }
                }
            }
        }

        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(
                modifier = Modifier.weight(1f),
                enabled = recordingFile?.exists() == true && !recording,
                onClick = {
                    val source = recordingFile ?: return@OutlinedButton
                    runCatching {
                        previewPlayer?.release()
                        previewPlayer = MediaPlayer().apply {
                            setDataSource(source.absolutePath)
                            setOnCompletionListener {
                                it.release()
                                previewPlayer = null
                            }
                            prepare()
                            start()
                        }
                        status = "Воспроизведение локальной записи."
                    }.onFailure {
                        status = it.message ?: "Не удалось воспроизвести запись."
                    }
                }
            ) { Text("Прослушать") }
            OutlinedButton(
                modifier = Modifier.weight(1f),
                enabled = recordingFile?.exists() == true && !recording,
                onClick = { exportLauncher.launch("yagodka-voice-" + System.currentTimeMillis() + ".ogg") }
            ) { Text("Экспорт OGG") }
        }

        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            color = MaterialTheme.colorScheme.surface
        ) {
            Text(status, modifier = Modifier.padding(14.dp), color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        }
    }
}
''', encoding="utf-8")

media_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
media_source = media_path.read_text(encoding="utf-8")
tab_anchor = 'listOf("Фото", "Видео", "Музыка", "Документы", "Редактор")'
if media_source.count(tab_anchor) != 1:
    raise RuntimeError("Media Hub tab list anchor missing or ambiguous")
media_source = media_source.replace(tab_anchor, 'listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Голос")', 1)
docs_anchor = '''            3 -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")
            else -> YagodkaEditorScreen()
'''
docs_replacement = '''            3 -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")
            4 -> YagodkaEditorScreen()
            else -> YagodkaVoiceStudioScreen()
'''
if media_source.count(docs_anchor) != 1:
    raise RuntimeError("Media Hub editor tab anchor missing or ambiguous")
media_path.write_text(media_source.replace(docs_anchor, docs_replacement, 1), encoding="utf-8")
