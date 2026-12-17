#!/usr/bin/env python3
"""Apply the personal Yagodka identity to the pinned GPL-3.0 Fast Messenger source."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
app_gradle = root / "app/build.gradle.kts"
source = app_gradle.read_text(encoding="utf-8")

def replace_gradle_block(text: str, marker: str, replacement: str) -> str:
    start = text.index(marker)
    brace = text.index("{", start)
    depth = 0
    for index in range(brace, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[:start] + replacement + text[index + 1:]
    raise RuntimeError(f"Unclosed Gradle block: {marker}")

source = replace_gradle_block(source, "    signingConfigs {", "")
source = replace_gradle_block(
    source,
    "    buildTypes {",
    '''    buildTypes {
        // Use the standard per-run Android debug key. Never reuse the upstream
        // project's private signing key for this personal derivative.
        named("debug") {
            // Keep the stable Yagodka application ID.
        }
    }'''
)
source = source.replace('applicationId = "dev.meloda.fastvk"', 'applicationId = "com.vknofeelings.app"')
source = source.replace("versionCode = 11", "versionCode = 10")
source = source.replace('versionName = "0.2.3"', 'versionName = "1.0.0"')
app_gradle.write_text(source, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text = manifest_text.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/ic_yagodka"')
manifest.write_text(manifest_text, encoding="utf-8")

strings = root / "core/ui/src/main/res/values/strings.xml"
strings_text = strings.read_text(encoding="utf-8")
strings_text = strings_text.replace(
    '<string name="app_name" translatable="false">Fast</string>',
    '<string name="app_name" translatable="false">Ягодка</string>'
)
strings.write_text(strings_text, encoding="utf-8")

debug_strings = root / "app/src/debug/res/values/strings.xml"
if debug_strings.exists():
    debug_text = debug_strings.read_text(encoding="utf-8")
    debug_text = debug_text.replace(
        '<string name="app_name" translatable="false">Fast Debug</string>',
        '<string name="app_name" translatable="false">Ягодка</string>'
    )
    debug_strings.write_text(debug_text, encoding="utf-8")

icon = root / "app/src/main/res/drawable/ic_yagodka.xml"
icon.parent.mkdir(parents=True, exist_ok=True)
icon.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#171923" android:pathData="M0,0h108v108h-108z" />
    <path android:fillColor="#67C587" android:pathData="M53,34 C42,18 31,23 30,31 C39,31 45,35 51,42 Z" />
    <path android:fillColor="#55AE78" android:pathData="M55,34 C64,17 78,22 79,31 C69,30 63,36 56,43 Z" />
    <path android:fillColor="#EA5578"
        android:pathData="M54,35 C39,35 28,46 31,61 C34,77 47,89 54,94 C62,88 75,76 78,61 C81,46 69,35 54,35 Z" />
    <path android:fillColor="#FFE8B5" android:pathData="M43,49a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M60,47a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M51,60a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M67,61a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M41,65a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M57,76a2,2 0,1 0,4 0a2,2 0,1 0,-4 0 M48,80a2,2 0,1 0,4 0a2,2 0,1 0,-4 0" />
</vector>
''', encoding="utf-8")



# --- Yagodka privacy and read-receipt controls ---
def replace_once(path: str, old_text: str, new_text: str) -> None:
    file_path = root / path
    content = file_path.read_text(encoding="utf-8")
    occurrences = content.count(old_text)
    if occurrences != 1:
        raise RuntimeError(
            f"Expected exactly one patch target in {path}, found {occurrences}: "
            f"{old_text[:100]!r}"
        )
    file_path.write_text(content.replace(old_text, new_text, 1), encoding="utf-8")

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    '    const val KEY_GENERAL = "general"\n',
    '    const val KEY_GENERAL = "general"\n'
    '    const val KEY_PRIVACY = "privacy"\n'
    '    const val KEY_PRIVACY_READ_MODE = "privacy_read_mode"\n'
    '    const val DEFAULT_PRIVACY_READ_MODE = 0\n'
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    '    object General {\n',
    '    object Privacy {\n'
    '        // 0 = normal, 1 = invisible (never send read receipts), 2 = manual.\n'
    '        var readMode: Int\n'
    '            get() = get(SettingsKeys.KEY_PRIVACY_READ_MODE, SettingsKeys.DEFAULT_PRIVACY_READ_MODE)\n'
    '            set(value) = put(SettingsKeys.KEY_PRIVACY_READ_MODE, value.coerceIn(0, 2))\n'
    '    }\n\n'
    '    object General {\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '        val generalTitle = SettingsItem.Title(\n',
    '        val privacyTitle = SettingsItem.Title(\n'
    '            key = SettingsKeys.KEY_PRIVACY,\n'
    '            title = UiText.Simple("Приватность Ягодки")\n'
    '        )\n'
    '        val privacyReadMode = SettingsItem.ListItem(\n'
    '            key = SettingsKeys.KEY_PRIVACY_READ_MODE,\n'
    '            title = UiText.Simple("Нечиталка сообщений"),\n'
    '            text = UiText.Simple("Выбери, когда Ягодка отправляет отметку о прочтении."),\n'
    '            valueClass = Int::class,\n'
    '            defaultValue = SettingsKeys.DEFAULT_PRIVACY_READ_MODE,\n'
    '            titles = listOf(\n'
    '                UiText.Simple("Обычный режим"),\n'
    '                UiText.Simple("Невидимое чтение"),\n'
    '                UiText.Simple("Ручное управление")\n'
    '            ),\n'
    '            values = listOf(0, 1, 2)\n'
    '        )\n'
    '        val privacyList = listOf(privacyTitle, privacyReadMode)\n\n'
    '        val generalTitle = SettingsItem.Title(\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '            accountList,\n            generalList,\n',
    '            accountList,\n            privacyList,\n            generalList,\n'
)

replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    'import dev.meloda.fast.datastore.UserSettings\n',
    'import dev.meloda.fast.datastore.AppSettings\n'
    'import dev.meloda.fast.datastore.UserSettings\n'
)

replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    '    private fun readConvo(peerId: Long, startMessageId: Long) {\n',
    '    private fun readConvo(peerId: Long, startMessageId: Long) {\n'
    '        // In invisible/manual modes opening a conversation must not send a read receipt.\n'
    '        if (AppSettings.Privacy.readMode == 1) return\n'
)

replace_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    '    private fun readMessage(message: VkMessage) {\n',
    '    private fun readMessage(message: VkMessage) {\n'
    '        // Invisible mode blocks even manual read receipts; manual mode keeps this action available.\n'
    '        if (AppSettings.Privacy.readMode == 1) return\n'
)


// --- Yagodka dark plum / strawberry interface pass ---
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.material3.NavigationBarItem\n",
    "import androidx.compose.material3.NavigationBarItem\n"
    "import androidx.compose.material3.NavigationBarItemDefaults\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "                containerColor = if (theme.enableBlur) Color.Transparent\n                else NavigationBarDefaults.containerColor\n",
    "                containerColor = if (theme.enableBlur) Color(0xCC17131F)\n                else Color(0xFF17131F)\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "                        alwaysShowLabel = false\n",
    "                        alwaysShowLabel = false,\n"
    "                        colors = NavigationBarItemDefaults.colors(\n"
    "                            selectedIconColor = Color(0xFFFF789B),\n"
    "                            unselectedIconColor = Color(0xFFB9AABD),\n"
    "                            indicatorColor = Color(0xFF432B43)\n"
    "                        )\n"
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "                        Text(\n"
    "                            text = stringResource(\n"
    "                                id = when {\n"
    "                                    networkState == NetworkState.DISCONNECTED -> R.string.title_no_network\n"
    "                                    screenState.isLoading -> R.string.title_loading\n"
    "                                    isArchive -> R.string.title_archive\n"
    "                                    else -> R.string.title_convos\n"
    "                                }\n"
    "                            ),\n"
    "                            maxLines = 1,\n"
    "                            overflow = TextOverflow.Ellipsis,\n"
    "                            style = MaterialTheme.typography.headlineSmall\n"
    "                        )\n",
    "                        Column {\n"
    "                            Text(\n"
    "                                text = if (isArchive) stringResource(R.string.title_archive) else \"Ягодка\",\n"
    "                                maxLines = 1,\n"
    "                                overflow = TextOverflow.Ellipsis,\n"
    "                                style = MaterialTheme.typography.titleLarge,\n"
    "                                color = MaterialTheme.colorScheme.onSurface\n"
    "                            )\n"
    "                            Text(\n"
    "                                text = when {\n"
    "                                    networkState == NetworkState.DISCONNECTED -> stringResource(R.string.title_no_network)\n"
    "                                    screenState.isLoading -> stringResource(R.string.title_loading)\n"
    "                                    isArchive -> \"Сохранённые диалоги\"\n"
    "                                    else -> \"Сообщения и беседы\"\n"
    "                                },\n"
    "                                style = MaterialTheme.typography.labelMedium,\n"
    "                                color = MaterialTheme.colorScheme.onSurfaceVariant\n"
    "                            )\n"
    "                        }\n"
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "                    colors = TopAppBarDefaults.topAppBarColors(\n"
    "                        containerColor = toolbarContainerColor.copy(\n"
    "                            alpha = if (currentTheme.enableBlur) toolbarColorAlpha else 1f\n"
    "                        )\n"
    "                    ),\n",
    "                    colors = TopAppBarDefaults.topAppBarColors(\n"
    "                        containerColor = Color(0xFF1B1521),\n"
    "                        titleContentColor = Color(0xFFFFF3F7),\n"
    "                        navigationIconContentColor = Color(0xFFFFB0C4),\n"
    "                        actionIconContentColor = Color(0xFFFFB0C4)\n"
    "                    ),\n"
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    "import androidx.compose.ui.unit.DpOffset\n",
    "import androidx.compose.ui.graphics.Color\n"
    "import androidx.compose.ui.unit.DpOffset\n"
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    "                Spacer(modifier = Modifier.statusBarsPadding())\n"
    "                Spacer(modifier = Modifier.height(24.dp))\n",
    "                Spacer(modifier = Modifier.statusBarsPadding())\n"
    "                Spacer(modifier = Modifier.height(18.dp))\n"
    "                Text(\n"
    "                    text = \"ЯГОДКА  •  ЛИЧНЫЙ ПРОФИЛЬ\",\n"
    "                    style = MaterialTheme.typography.labelLarge,\n"
    "                    color = Color(0xFFFF789B)\n"
    "                )\n"
    "                Spacer(modifier = Modifier.height(24.dp))\n"
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    "                    style = MaterialTheme.typography.headlineLarge\n",
    "                    style = MaterialTheme.typography.headlineLarge,\n"
    "                    color = Color(0xFFFFF3F7)\n"
)
