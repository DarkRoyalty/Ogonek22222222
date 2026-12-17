#!/usr/bin/env python3
"""Add selective restore controls to the Yagodka Backup Engine."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
source = path.read_text(encoding="utf-8")

def patch(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"YagodkaSystemsScreen.kt: expected one anchor, found {count}: {old[:100]!r}")
    source = source.replace(old, new, 1)

patch(
'''    var favorites by remember { mutableStateOf(favoritesStore.getAll()) }
''',
'''    var favorites by remember { mutableStateOf(favoritesStore.getAll()) }
    var restoreSettingsSelected by remember { mutableStateOf(true) }
    var restoreConversationsSelected by remember { mutableStateOf(true) }
    var restoreFavoritesSelected by remember { mutableStateOf(true) }
    var restoreMusicQueueSelected by remember { mutableStateOf(true) }
'''
)
patch(
'''                    pendingBackup = validation.backup
''',
'''                    pendingBackup = validation.backup
                    restoreSettingsSelected = true
                    restoreConversationsSelected = true
                    restoreFavoritesSelected = true
                    restoreMusicQueueSelected = true
'''
)
patch(
'''                pendingBackup?.let { backup ->
''',
'''                pendingBackup?.let { backup ->
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = restoreSettingsSelected, onCheckedChange = { restoreSettingsSelected = it })
                        Text("Настройки (" + backup.settings.size + ")")
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = restoreConversationsSelected, onCheckedChange = { restoreConversationsSelected = it })
                        Text("Беседы (" + backup.conversations.size + ")")
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = restoreFavoritesSelected, onCheckedChange = { restoreFavoritesSelected = it })
                        Text("Избранное (" + backup.favorites.size + ")")
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = restoreMusicQueueSelected, onCheckedChange = { restoreMusicQueueSelected = it })
                        Text("Музыкальная очередь (" + backup.musicQueue.size + ")")
                    }
'''
)
patch(
'''                        conversationStore.replaceAll(backup.conversations)
''',
'''                        if (restoreConversationsSelected) conversationStore.replaceAll(backup.conversations)
'''
)
patch(
'''                        favoritesStore.replaceAll(backup.favorites)
''',
'''                        if (restoreFavoritesSelected) favoritesStore.replaceAll(backup.favorites)
'''
)
patch(
'''                        musicQueueStore.replaceAll(backup.musicQueue)
''',
'''                        if (restoreMusicQueueSelected) musicQueueStore.replaceAll(backup.musicQueue)
'''
)
patch(
'''                        backup.settings["appearance_color_scheme"]?.toIntOrNull()?.let { AppSettings.Appearance.selectedColorScheme = it }
''',
'''                        if (restoreSettingsSelected) {
                            backup.settings["appearance_color_scheme"]?.toIntOrNull()?.let { AppSettings.Appearance.selectedColorScheme = it }
'''
)
patch(
'''                        backup.settings["yagodka_privacy_lock_timeout"]?.toIntOrNull()?.let { privacyCenter.lockTimeoutSeconds = it }
''',
'''                            backup.settings["yagodka_privacy_lock_timeout"]?.toIntOrNull()?.let { privacyCenter.lockTimeoutSeconds = it }
                        }
'''
)
patch(
'''                        }) { Text("Подтвердить восстановление") }
''',
'''                        }) { Text("Восстановить выбранное") }
                        OutlinedButton(onClick = {
                            pendingBackup = null
                            status = "Восстановление отменено. Текущие данные не изменены."
                        }) { Text("Отмена") }
'''
)
path.write_text(source, encoding="utf-8")
print("Yagodka Backup Engine selective restore controls installed.")
