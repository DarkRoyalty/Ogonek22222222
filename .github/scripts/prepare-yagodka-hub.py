#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative, old, new):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {source.count(old)}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

icon_dir = root / "core/ui/src/main/res/drawable"
icon_dir.mkdir(parents=True, exist_ok=True)
(icon_dir / "ic_yagodka_hub_24.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
<path android:fillColor="#FF000000" android:pathData="M12,2.5c-1.7,0 -3.1,1.2 -3.4,2.8C6.8,4.8 5,6.2 5,8.1c0,1.2 0.6,2.2 1.6,2.8C5,12 4,13.8 4,15.7 4,19.2 7.2,22 12,22s8,-2.8 8,-6.3c0,-1.9 -1,-3.7 -2.6,-4.8 1,-0.6 1.6,-1.6 1.6,-2.8 0,-1.9 -1.8,-3.3 -3.6,-2.8C15.1,3.7 13.7,2.5 12,2.5zM9,13a1,1 0,1 1,0 -2,1 1,0 0,1 1,2zM15,13a1,1 0,1 1,0 -2,1 1,0 0,1 1,2zM9,17c1.8,1.2 4.2,1.2 6,0" />
</vector>
''', encoding="utf-8")

strings = root / "core/ui/src/main/res/values/strings.xml"
src = strings.read_text(encoding="utf-8")
if 'name="title_yagodka_hub"' not in src:
    if src.count("</resources>") != 1:
        raise RuntimeError("strings.xml terminator not found")
    strings.write_text(src.replace("</resources>", '    <string name="title_yagodka_hub">Инструменты</string>\n</resources>', 1), encoding="utf-8")

patch("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
      "@Serializable\nobject YagodkaHome\n\n@Serializable\nobject MainGraph",
      "@Serializable\nobject YagodkaHome\n\n@Serializable\nobject YagodkaSystems\n\n@Serializable\nobject MainGraph")
patch("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
      "            route = YagodkaHome,\n        ),\n",
      "            route = YagodkaHome,\n        ),\n        BottomNavigationItem(\n            titleResId = R.string.title_yagodka_hub,\n            selectedIconResId = R.drawable.ic_yagodka_hub_24,\n            unselectedIconResId = R.drawable.ic_yagodka_hub_24,\n            route = YagodkaSystems,\n        ),\n")
patch("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
      "import dev.meloda.fast.navigation.YagodkaHome\n",
      "import dev.meloda.fast.navigation.YagodkaHome\nimport dev.meloda.fast.navigation.YagodkaSystems\n")
patch("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
      "                        friendsScreen(\n",
      "                        composable<YagodkaSystems> {\n                            YagodkaSystemsScreen()\n                        }\n                        friendsScreen(\n")

screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
screen.parent.mkdir(parents=True, exist_ok=True)
screen.write_text(r'''package dev.meloda.fast.presentation

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import dev.meloda.fast.yagodka.data.BackupValidation
import dev.meloda.fast.yagodka.data.YagodkaBackup
import dev.meloda.fast.yagodka.data.YagodkaBackupCodec
import dev.meloda.fast.yagodka.data.YagodkaConversationStore
import dev.meloda.fast.yagodka.privacy.YagodkaPrivacyCenter
import java.time.Instant

private val HubAccent = androidx.compose.ui.graphics.Color(0xFFFF789B)

@Composable
fun YagodkaSystemsScreen() {
    val context = LocalContext.current
    val conversationStore = remember { YagodkaConversationStore(context) }
    val privacyCenter = remember { YagodkaPrivacyCenter(context) }
    var status by remember { mutableStateOf("Локальные данные хранятся на этом устройстве.") }
    var pendingBackup by remember { mutableStateOf<YagodkaBackup?>(null) }
    var cacheBytes by remember { mutableStateOf(privacyCenter.cacheSizeBytes(context)) }

    val exportLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri == null) status = "Экспорт отменён."
        else runCatching {
            val backup = YagodkaBackupCodec.create(
                createdAt = Instant.now().toString(),
                appVersion = "1.0.0",
                settings = emptyMap(),
                conversations = conversationStore.getAll()
            )
            context.contentResolver.openOutputStream(uri)?.bufferedWriter()?.use {
                it.write(YagodkaBackupCodec.encode(backup))
            } ?: error("Не удалось открыть файл для записи")
            status = "Резервная копия создана. Локальных записей: \${backup.conversations.size}."
        }.onFailure {
            status = "Ошибка экспорта: \${it.message ?: "неизвестная ошибка"}"
        }
    }

    val importLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri == null) status = "Импорт отменён."
        else runCatching {
            context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: error("Не удалось прочитать файл")
        }.onSuccess { raw ->
            when (val validation = YagodkaBackupCodec.validateAndDecode(raw)) {
                is BackupValidation.Valid -> {
                    pendingBackup = validation.backup
                    status = "Файл проверен. Найдено записей: \${validation.backup.conversations.size}. Подтверди восстановление."
                }
                is BackupValidation.Invalid -> {
                    pendingBackup = null
                    status = "Резервная копия отклонена: \${validation.reason}."
                }
            }
        }.onFailure {
            pendingBackup = null
            status = "Не удалось прочитать резервную копию: \${it.message ?: "ошибка файла"}."
        }
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT", color = HubAccent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                Text("Инструменты", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Медиатека, защита данных и обслуживание приложения.", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        item {
            HubCard("Резервное копирование", "Экспорт и восстановление локальных категорий, меток и псевдонимов бесед.") {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { exportLauncher.launch("yagodka-backup.json") }) { Text("Создать копию") }
                    OutlinedButton(onClick = { importLauncher.launch(arrayOf("application/json", "text/*")) }) { Text("Восстановить") }
                }
                pendingBackup?.let { backup ->
                    Text("Проверено: \${backup.conversations.size} записей · \${backup.createdAt}", color = HubAccent, style = MaterialTheme.typography.bodySmall)
                    Button(onClick = {
                        conversationStore.replaceAll(backup.conversations)
                        pendingBackup = null
                        status = "Локальные метки и категории восстановлены."
                    }) { Text("Подтвердить восстановление") }
                }
            }
        }
        item {
            HubCard("Приватность и память", "Очистка только временного кэша. Авторизация, настройки и файлы приложения не затрагиваются.") {
                Text("Размер временного кэша: \${formatBytes(cacheBytes)}", style = MaterialTheme.typography.bodyMedium)
                OutlinedButton(onClick = {
                    val cleared = privacyCenter.clearDisposableCache(context)
                    cacheBytes = privacyCenter.cacheSizeBytes(context)
                    status = "Очищено временных данных: \${formatBytes(cleared)}."
                }) { Text("Очистить кэш") }
            }
        }
        item {
            HubCard("Медиатека VK", "Единая точка для фотографий, видео, музыки и документов.") {
                HubCategory("▧", "Фотографии", "Фотоальбомы и просмотр изображений")
                HubCategory("▷", "Видео", "Видеозаписи и просмотр")
                HubCategory("♫", "Музыка", "Аудиозаписи и очередь воспроизведения")
                HubCategory("▤", "Документы", "Файлы и вложения бесед")
                Text("Подборка доступных медиа уже отображается на главной. Полные каталоги зависят от доступных методов VK API и прав аккаунта.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
            }
        }
        item {
            Surface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
                Text(status, modifier = Modifier.padding(14.dp), style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

@Composable
private fun HubCard(title: String, subtitle: String, content: @Composable () -> Unit) {
    Card(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
        Column(modifier = Modifier.padding(17.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            content()
        }
    }
}

@Composable
private fun HubCategory(marker: String, title: String, subtitle: String) {
    Row(modifier = Modifier.fillMaxWidth().padding(vertical = 3.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(marker, color = HubAccent, fontWeight = FontWeight.Bold)
        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(title, fontWeight = FontWeight.SemiBold)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

private fun formatBytes(value: Long): String = when {
    value >= 1024L * 1024L -> "%.1f МБ".format(value / (1024.0 * 1024.0))
    value >= 1024L -> "%.0f КБ".format(value / 1024.0)
    else -> "\$value Б"
}
''', encoding="utf-8")

print("Yagodka NEXT Systems Hub installed.")
