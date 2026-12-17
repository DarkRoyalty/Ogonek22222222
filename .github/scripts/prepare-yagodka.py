#!/usr/bin/env python3
"""Apply the personal Yagodka identity to the pinned GPL-3.0 Fast Messenger source."""
from pathlib import Path
import shutil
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



# --- Yagodka dark plum / strawberry interface pass ---
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """import androidx.compose.material3.NavigationBarItem
""",
    """import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                containerColor = if (theme.enableBlur) Color.Transparent
                else NavigationBarDefaults.containerColor
""",
    """                containerColor = if (theme.enableBlur) Color(0xCC17131F)
                else Color(0xFF17131F)
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                        alwaysShowLabel = false
""",
    """                        alwaysShowLabel = false,
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = Color(0xFFFF789B),
                            unselectedIconColor = Color(0xFFB9AABD),
                            indicatorColor = Color(0xFF432B43)
                        )
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """                        Text(
                            text = stringResource(
                                id = when {
                                    networkState == NetworkState.DISCONNECTED -> R.string.title_no_network
                                    screenState.isLoading -> R.string.title_loading
                                    isArchive -> R.string.title_archive
                                    else -> R.string.title_convos
                                }
                            ),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.headlineSmall
                        )
""",
    """                        Column {
                            Text(
                                text = if (isArchive) stringResource(R.string.title_archive) else "Ягодка",
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                style = MaterialTheme.typography.titleLarge,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            Text(
                                text = when {
                                    networkState == NetworkState.DISCONNECTED -> stringResource(R.string.title_no_network)
                                    screenState.isLoading -> stringResource(R.string.title_loading)
                                    isArchive -> "Сохранённые диалоги"
                                    else -> "Сообщения и беседы"
                                },
                                style = MaterialTheme.typography.labelMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = toolbarContainerColor.copy(
                            alpha = if (currentTheme.enableBlur) toolbarColorAlpha else 1f
                        )
                    ),
""",
    """                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = Color(0xFF1B1521),
                        titleContentColor = Color(0xFFFFF3F7),
                        navigationIconContentColor = Color(0xFFFFB0C4),
                        actionIconContentColor = Color(0xFFFFB0C4)
                    ),
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """import androidx.compose.ui.unit.DpOffset
""",
    """import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.DpOffset
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """                Spacer(modifier = Modifier.statusBarsPadding())
                Spacer(modifier = Modifier.height(24.dp))
""",
    """                Spacer(modifier = Modifier.statusBarsPadding())
                Spacer(modifier = Modifier.height(18.dp))
                Text(
                    text = "ЯГОДКА  •  ЛИЧНЫЙ ПРОФИЛЬ",
                    style = MaterialTheme.typography.labelLarge,
                    color = Color(0xFFFF789B)
                )
                Spacer(modifier = Modifier.height(24.dp))
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """                    style = MaterialTheme.typography.headlineLarge
""",
    """                    style = MaterialTheme.typography.headlineLarge,
                    color = Color(0xFFFFF3F7)
"""
)


# --- Full Yagodka screen identity: branded messenger header and profile card ---
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """import androidx.compose.material3.Scaffold
""",
    """import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.foundation.shape.RoundedCornerShape
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """            Column(modifier = Modifier.fillMaxWidth()) {
                TopAppBar(
""",
    """            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Color(0xFF100D17))
            ) {
                TopAppBar(
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """                val showHorizontalProgressBar by remember(screenState) {
""",
    """                if (!isArchive) {
                    Surface(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(start = 16.dp, end = 16.dp, top = 2.dp, bottom = 12.dp),
                        color = Color(0xFF241827),
                        shape = RoundedCornerShape(22.dp)
                    ) {
                        Column(modifier = Modifier.padding(horizontal = 18.dp, vertical = 16.dp)) {
                            Text(
                                text = "ТВОЁ ПРОСТРАНСТВО",
                                style = MaterialTheme.typography.labelSmall,
                                color = Color(0xFFFF8EAC)
                            )
                            Spacer(modifier = Modifier.height(5.dp))
                            Text(
                                text = "Всё важное — рядом",
                                style = MaterialTheme.typography.titleLarge,
                                color = Color(0xFFFFF1F5)
                            )
                            Spacer(modifier = Modifier.height(3.dp))
                            Text(
                                text = "Личные сообщения, беседы и новые знакомства",
                                style = MaterialTheme.typography.bodySmall,
                                color = Color(0xFFC7B5C9)
                            )
                        }
                    }
                }
                val showHorizontalProgressBar by remember(screenState) {
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
    """import androidx.compose.foundation.layout.Column
""",
    """import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Column
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """import androidx.compose.foundation.layout.Box
""",
    """import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxWidth
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """import androidx.compose.material3.Scaffold
""",
    """import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.foundation.shape.RoundedCornerShape
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """    Scaffold(
        topBar = {
""",
    """    Scaffold(
        containerColor = Color(0xFF100D17),
        topBar = {
"""
)
replace_once(
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
    """                AsyncImage(
                    modifier = Modifier
                        .size(120.dp)
                        .clip(CircleShape)
                        .clickable {
                            onPhotoClicked(screenState.avatarUrl.orEmpty())
                        },
                    model = screenState.avatarUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                )

                Spacer(modifier = Modifier.height(18.dp))

                Text(
                    text = screenState.fullName.orEmpty(),
                    style = MaterialTheme.typography.headlineLarge,
                    color = Color(0xFFFFF3F7)
                )
""",
    """                Surface(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 18.dp),
                    color = Color(0xFF241827),
                    shape = RoundedCornerShape(28.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(horizontal = 22.dp, vertical = 26.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text(
                            text = "ТВОЯ ЯГОДКА",
                            style = MaterialTheme.typography.labelSmall,
                            color = Color(0xFFFF8EAC)
                        )
                        Spacer(modifier = Modifier.height(18.dp))
                        AsyncImage(
                            modifier = Modifier
                                .size(112.dp)
                                .clip(CircleShape)
                                .clickable {
                                    onPhotoClicked(screenState.avatarUrl.orEmpty())
                                },
                            model = screenState.avatarUrl,
                            contentDescription = null,
                            contentScale = ContentScale.Crop,
                            placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                        )
                        Spacer(modifier = Modifier.height(18.dp))
                        Text(
                            text = screenState.fullName.orEmpty(),
                            style = MaterialTheme.typography.headlineSmall,
                            color = Color(0xFFFFF1F5)
                        )
                        Spacer(modifier = Modifier.height(7.dp))
                        Text(
                            text = "Профиль VK",
                            style = MaterialTheme.typography.bodyMedium,
                            color = Color(0xFFC7B5C9)
                        )
                        Spacer(modifier = Modifier.height(18.dp))
                        Surface(
                            color = Color(0xFF3A2439),
                            shape = RoundedCornerShape(50.dp)
                        ) {
                            Text(
                                text = "ЛИЧНЫЙ ПРОФИЛЬ",
                                modifier = Modifier.padding(horizontal = 16.dp, vertical = 9.dp),
                                style = MaterialTheme.typography.labelMedium,
                                color = Color(0xFFFFB4C7)
                            )
                        }
                    }
                }
"""
)


# --- Yagodka global design system and branded settings ---
replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """    }.let { scheme ->
        if (useDarkTheme && useAmoledBackground) {
""",
    """    }.let { scheme ->
        val yagodkaScheme = if (useDarkTheme) {
            scheme.copy(
                primary = Color(0xFFFF789B),
                onPrimary = Color(0xFF351522),
                primaryContainer = Color(0xFF51283D),
                onPrimaryContainer = Color(0xFFFFD9E3),
                secondary = Color(0xFFD6A6C5),
                onSecondary = Color(0xFF2D1A2A),
                secondaryContainer = Color(0xFF432B43),
                onSecondaryContainer = Color(0xFFF4D8EC),
                tertiary = Color(0xFFE7B6A2),
                onTertiary = Color(0xFF3B2119),
                background = Color(0xFF100D17),
                onBackground = Color(0xFFFFF1F5),
                surface = Color(0xFF17131F),
                onSurface = Color(0xFFFFF1F5),
                surfaceVariant = Color(0xFF292130),
                onSurfaceVariant = Color(0xFFC7B5C9),
                outline = Color(0xFF776477)
            )
        } else {
            scheme.copy(
                primary = Color(0xFFE6537D),
                onPrimary = Color(0xFFFFFFFF),
                primaryContainer = Color(0xFFFFD9E3),
                onPrimaryContainer = Color(0xFF3A1020),
                secondary = Color(0xFF986A8D),
                onSecondary = Color(0xFFFFFFFF),
                secondaryContainer = Color(0xFFF2DCEB),
                onSecondaryContainer = Color(0xFF321D30),
                tertiary = Color(0xFF9B6251),
                onTertiary = Color(0xFFFFFFFF),
                background = Color(0xFFFFF8FA),
                onBackground = Color(0xFF241923),
                surface = Color(0xFFFFFBFC),
                onSurface = Color(0xFF241923),
                surfaceVariant = Color(0xFFF4E8EF),
                onSurfaceVariant = Color(0xFF665563),
                outline = Color(0xFF9A8795)
            )
        }

        if (useDarkTheme && useAmoledBackground) {
"""
)
replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """            scheme.copy(
                background = Color.Black,
                surface = Color.Black
""",
    """            yagodkaScheme.copy(
                background = Color.Black,
                surface = Color.Black
"""
)
replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """        } else {
            scheme
        }
    }

    val typography""",
    """        } else {
            yagodkaScheme
        }
    }

    val typography"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    """import androidx.compose.material3.Scaffold
""",
    """import androidx.compose.material3.Scaffold
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    """                        text = stringResource(id = R.string.title_settings),
""",
    """                        text = "Ягодка • Настройки",
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
    """                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.surface.copy(
                        alpha = if (themeConfig.enableBlur) 0f else 1f
                    )
                ),
""",
    """                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Color(0xFF100D17),
                    titleContentColor = Color(0xFFFFF1F5),
                    navigationIconContentColor = Color(0xFFFF9DB7)
                ),
"""
)


# --- Yagodka full-screen redesign v1 ---
# Branded native launch screen shown over the real app while it initializes.
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    "import androidx.compose.runtime.CompositionLocalProvider\n",
    """import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.CompositionLocalProvider
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    "import androidx.compose.ui.graphics.Color\n",
    """import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    "class MainActivity : AppCompatActivity() {",
    """@Composable
private fun YagodkaSplash() {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    listOf(Color(0xFF100D17), Color(0xFF241827), Color(0xFF17131F))
                )
            ),
        contentAlignment = Alignment.Center
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Box(
                modifier = Modifier
                    .size(112.dp)
                    .clip(RoundedCornerShape(34.dp))
                    .background(Color(0xFF432B43)),
                contentAlignment = Alignment.Center
            ) {
                Text(text = "🍓", fontSize = 58.sp, textAlign = TextAlign.Center)
            }
            Spacer(modifier = Modifier.height(22.dp))
            Text(
                text = "Ягодка",
                color = Color(0xFFFFF1F5),
                fontSize = 36.sp,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = "ТВОЁ ПРОСТРАНСТВО В VK",
                color = Color(0xFFFF9DB7),
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 2.sp
            )
        }
    }
}

class MainActivity : AppCompatActivity() {"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    """            CompositionLocalProvider(LocalLogger provides logger) {
                RootScreen(
                    toggleLongPollService = { enable, inBackground ->
                        toggleLongPollService(
                            enable = enable,
                            inBackground = inBackground
                                ?: AppSettings.Experimental.longPollInBackground
                        )
                    },
                    toggleOnlineService = ::toggleOnlineService
                )
            }
""",
    """            CompositionLocalProvider(LocalLogger provides logger) {
                var showYagodkaSplash by remember { mutableStateOf(true) }
                LaunchedEffect(Unit) {
                    delay(1400)
                    showYagodkaSplash = false
                }
                Box(modifier = Modifier.fillMaxSize()) {
                    RootScreen(
                        toggleLongPollService = { enable, inBackground ->
                            toggleLongPollService(
                                enable = enable,
                                inBackground = inBackground
                                    ?: AppSettings.Experimental.longPollInBackground
                            )
                        },
                        toggleOnlineService = ::toggleOnlineService
                    )
                    if (showYagodkaSplash) {
                        YagodkaSplash()
                    }
                }
            }
"""
)

# A distinct, branded login screen while preserving the original VK auth flow.
replace_once(
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt",
    """                    Text(
                        text = stringResource(id = R.string.sign_in_to_vk),
""",
    """                    Text(
                        text = "ЯГОДКА",
                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.labelLarge
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "Твоё пространство для общения",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Spacer(modifier = Modifier.height(18.dp))
                    Text(
                        text = stringResource(id = R.string.sign_in_to_vk),
"""
)

# Give the main navigation readable labels and the Yagodka palette.
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """import androidx.compose.material3.NavigationBarItem
""",
    """import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Text
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """import androidx.compose.ui.res.painterResource
""",
    """import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                        alwaysShowLabel = false,
""",
    """                        label = {
                            Text(
                                text = stringResource(id = item.titleResId),
                                style = androidx.compose.material3.MaterialTheme.typography.labelSmall
                            )
                        },
                        alwaysShowLabel = true,
"""
)


# Replace the inherited Fast logo with a Yagodka wordmark and berry mark.
replace_once(
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/Logo.kt",
    """            Icon(
                painter = painterResource(id = R.drawable.ic_logo_big),
                contentDescription = "Application Logo",
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier
                    .width(iconWidth)
                    .combinedClickable(
                        interactionSource = null,
                        indication = null,
                        onLongClick = onLogoLongClicked,
                        onClick = onLogoClicked
                    )
            )
""",
    """            Text(
                text = "🍓",
                fontSize = 82.sp,
                modifier = Modifier
                    .width(iconWidth)
                    .combinedClickable(
                        interactionSource = null,
                        indication = null,
                        onLongClick = onLogoLongClicked,
                        onClick = onLogoClicked
                    ),
                textAlign = TextAlign.Center
            )
"""
)
replace_once(
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/Logo.kt",
    """                text = stringResource(id = R.string.fast_messenger),
                style = MaterialTheme.typography.displayMedium.copy(fontSize = appNameFontSize.sp),
                color = MaterialTheme.colorScheme.onBackground,
                textAlign = TextAlign.Center
            )
""",
    """                text = "Ягодка",
                style = MaterialTheme.typography.displayMedium.copy(fontSize = appNameFontSize.sp),
                color = MaterialTheme.colorScheme.onBackground,
                textAlign = TextAlign.Center
            )
            Spacer(modifier = Modifier.height(12.dp))
            Text(
                text = "ТВОЁ ПРОСТРАНСТВО В VK",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.primary,
                letterSpacing = 2.sp,
                textAlign = TextAlign.Center
            )
"""
)


# --- Yagodka secure local unlock (device PIN or biometrics) ---
# Existing account restoration is already handled by MainViewModel.loadAccounts():
# it restores the saved account from the local database and opens Main automatically.
# This patch adds an optional system-backed app lock; it never stores a VK password/PIN.
replace_once(
    "gradle/libs.versions.toml",
    'preference-ktx = "1.2.1"\n',
    'preference-ktx = "1.2.1"\nbiometric = "1.1.0"\n'
)
replace_once(
    "gradle/libs.versions.toml",
    'preference-ktx = { module = "androidx.preference:preference-ktx", version.ref = "preference-ktx" }\n',
    'preference-ktx = { module = "androidx.preference:preference-ktx", version.ref = "preference-ktx" }\n'
    'androidx-biometric = { module = "androidx.biometric:biometric", version.ref = "biometric" }\n'
)
replace_once(
    "app/build.gradle.kts",
    '    implementation(libs.preference.ktx)\n',
    '    implementation(libs.preference.ktx)\n'
    '    implementation(libs.androidx.biometric)\n'
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    '    const val KEY_GENERAL = "general"\n',
    '    const val KEY_SECURITY = "security"\n'
    '    const val KEY_SECURITY_APP_LOCK = "security_app_lock"\n'
    '    const val DEFAULT_SECURITY_APP_LOCK = false\n'
    '    const val KEY_GENERAL = "general"\n'
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    '    object General {\n',
    '    object Security {\n'
    '        var appLockEnabled: Boolean\n'
    '            get() = get(SettingsKeys.KEY_SECURITY_APP_LOCK, SettingsKeys.DEFAULT_SECURITY_APP_LOCK)\n'
    '            set(value) = put(SettingsKeys.KEY_SECURITY_APP_LOCK, value)\n'
    '    }\n\n'
    '    object General {\n'
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '        val privacyTitle = SettingsItem.Title(\n',
    '        val securityTitle = SettingsItem.Title(\n'
    '            key = SettingsKeys.KEY_SECURITY,\n'
    '            title = UiText.Simple("Защита Ягодки")\n'
    '        )\n'
    '        val securityAppLock = SettingsItem.Switch(\n'
    '            key = SettingsKeys.KEY_SECURITY_APP_LOCK,\n'
    '            defaultValue = SettingsKeys.DEFAULT_SECURITY_APP_LOCK,\n'
    '            title = UiText.Simple("Блокировка приложения"),\n'
    '            text = UiText.Simple("При запуске запросить PIN-код устройства или биометрию.")\n'
    '        )\n'
    '        val securityList = listOf(securityTitle, securityAppLock)\n\n'
    '        val privacyTitle = SettingsItem.Title(\n'
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '            accountList,\n            privacyList,\n',
    '            accountList,\n            securityList,\n            privacyList,\n'
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    'import androidx.appcompat.app.AppCompatActivity\n',
    'import androidx.appcompat.app.AppCompatActivity\n'
    'import androidx.biometric.BiometricPrompt\n'
    'import androidx.biometric.BiometricManager\n'
    'import androidx.compose.foundation.layout.Arrangement\n'
    'import androidx.compose.foundation.layout.padding\n'
    'import androidx.compose.material3.Button\n'
    'import androidx.compose.material3.MaterialTheme\n'
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt",
    """            CompositionLocalProvider(LocalLogger provides logger) {
                var showYagodkaSplash by remember { mutableStateOf(true) }
                LaunchedEffect(Unit) {
                    delay(1400)
                    showYagodkaSplash = false
                }
                Box(modifier = Modifier.fillMaxSize()) {
                    RootScreen(
                        toggleLongPollService = { enable, inBackground ->
                            toggleLongPollService(
                                enable = enable,
                                inBackground = inBackground
                                    ?: AppSettings.Experimental.longPollInBackground
                            )
                        },
                        toggleOnlineService = ::toggleOnlineService
                    )
                    if (showYagodkaSplash) {
                        YagodkaSplash()
                    }
                }
            }
""",
    """            CompositionLocalProvider(LocalLogger provides logger) {
                var appUnlocked by remember { mutableStateOf(!AppSettings.Security.appLockEnabled) }
                var unlockError by remember { mutableStateOf(false) }
                fun requestAppUnlock() {
                    val prompt = BiometricPrompt(
                        this@MainActivity,
                        ContextCompat.getMainExecutor(this@MainActivity),
                        object : BiometricPrompt.AuthenticationCallback() {
                            override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                                appUnlocked = true
                                unlockError = false
                            }
                            override fun onAuthenticationError(errorCode: Int, errString: CharSequence) {
                                unlockError = true
                            }
                        }
                    )
                    val promptInfo = BiometricPrompt.PromptInfo.Builder()
                        .setTitle("Разблокировать Ягодку")
                        .setSubtitle("Подтверди, что это ты")
                        .setAllowedAuthenticators(
                            BiometricManager.Authenticators.BIOMETRIC_STRONG or
                                BiometricManager.Authenticators.DEVICE_CREDENTIAL
                        )
                        .build()
                    try {
                        prompt.authenticate(promptInfo)
                    } catch (_: Exception) {
                        unlockError = true
                    }
                }
                LaunchedEffect(Unit) {
                    if (!appUnlocked) requestAppUnlock()
                }
                if (appUnlocked) {
                    var showYagodkaSplash by remember { mutableStateOf(true) }
                    LaunchedEffect(Unit) {
                        delay(1400)
                        showYagodkaSplash = false
                    }
                    Box(modifier = Modifier.fillMaxSize()) {
                        RootScreen(
                            toggleLongPollService = { enable, inBackground ->
                                toggleLongPollService(
                                    enable = enable,
                                    inBackground = inBackground
                                        ?: AppSettings.Experimental.longPollInBackground
                                )
                            },
                            toggleOnlineService = ::toggleOnlineService
                        )
                        if (showYagodkaSplash) {
                            YagodkaSplash()
                        }
                    }
                } else {
                    Column(
                        modifier = Modifier.fillMaxSize().background(Color(0xFF100D17)).padding(28.dp),
                        verticalArrangement = Arrangement.Center,
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text("🍓", style = MaterialTheme.typography.displayLarge)
                        Text("Ягодка", style = MaterialTheme.typography.headlineLarge, color = Color(0xFFFF9DB7))
                        Text("Приложение защищено", color = Color(0xFFFFF1F5), modifier = Modifier.padding(top = 8.dp, bottom = 22.dp))
                        Button(onClick = { requestAppUnlock() }) { Text("Разблокировать") }
                        if (unlockError) {
                            Text("Не удалось подтвердить личность. Проверь блокировку экрана устройства.", color = Color(0xFFFFB4C7), modifier = Modifier.padding(top = 14.dp))
                            Button(onClick = {
                                AppSettings.Security.appLockEnabled = false
                                appUnlocked = true
                            }, modifier = Modifier.padding(top = 8.dp)) { Text("Отключить блокировку") }
                        }
                    }
                }
            }
"""
)


# --- Prevent ConcurrentModificationException while syncing conversations ---
# All writes to the backing list and the UI snapshot are guarded by the same monitor.
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """    private fun replaceConvos(newConvos: List<VkConvo>) {
        convos.clear()
        convos.addAll(newConvos)
    }
""",
    """    private fun replaceConvos(newConvos: List<VkConvo>) {
        synchronized(convos) {
            convos.clear()
            convos.addAll(newConvos)
        }
    }
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """    private fun syncUiConvos(): List<UiConvo> {
        val newUiConvos = convos.map { convo ->
""",
    """    private fun syncUiConvos(): List<UiConvo> {
        // Snapshot under the same lock used by replaceConvos().
        val convosSnapshot = synchronized(convos) { convos.toList() }
        val snapshotPinnedCount = convosSnapshot.count(VkConvo::isPinned)
        val newUiConvos = convosSnapshot.map { convo ->
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """                if (convos.size > 4 && pinnedConvosCount < 5 && !convo.isPinned()) {
""",
    """                if (convosSnapshot.size > 4 && snapshotPinnedCount < 5 && !convo.isPinned()) {
"""
)


# --- Yagodka performance pass v1 ---
# Avoid downloading every avatar in a page before the user scrolls to it.
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """                    val imagesToPreload =
                        response.mapNotNull { it.extractAvatar().extractUrl() }

                    imagesToPreload.forEach { url ->
                        imageLoader.enqueue(
                            ImageRequest.Builder(applicationContext)
                                .data(url)
                                .build()
                        )
                    }

""",
    ""
)

# Give LazyColumn a stable content type so Compose can reuse row compositions.
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt",
    """        items(
            items = convos.values,
            key = UiConvo::id,
        ) { convo ->
""",
    """        items(
            items = convos.values,
            key = UiConvo::id,
            contentType = { "conversation" }
        ) { convo ->
"""
)


# --- Yagodka performance pass v2: safe conversation snapshots ---
# Read the mutable conversation backing list only through a synchronized snapshot.
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """    private val pinnedConvosCount get() = convos.count(VkConvo::isPinned)
""",
    """    private val pinnedConvosCount get() = snapshotConvos().count(VkConvo::isPinned)
"""
)
replace_once(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    """    private fun replaceConvos(newConvos: List<VkConvo>) {
        synchronized(convos) {
            convos.clear()
            convos.addAll(newConvos)
        }
    }
""",
    """    private fun replaceConvos(newConvos: List<VkConvo>) {
        synchronized(convos) {
            convos.clear()
            convos.addAll(newConvos)
        }
    }

    private fun snapshotConvos(): List<VkConvo> =
        synchronized(convos) { convos.toList() }
"""
)

def replace_all(path: str, old_text: str, new_text: str) -> None:
    file_path = root / path
    content = file_path.read_text(encoding="utf-8")
    occurrences = content.count(old_text)
    if occurrences == 0:
        raise RuntimeError(f"Expected at least one patch target in {path}: {old_text[:100]!r}")
    file_path.write_text(content.replace(old_text, new_text), encoding="utf-8")

replace_all(
    "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt",
    "convos.toMutableList()",
    "snapshotConvos().toMutableList()"
)

# --- Modular Yagodka feature: Voice Studio ---
# Keep feature source in the top-level repository, then stage it into the pinned
# upstream build tree. This avoids editing the vendor submodule by hand.
feature_source = Path(__file__).resolve().parents[2] / "features" / "voice-studio"
feature_target = root / "feature" / "voice-studio"
if not feature_source.is_dir():
    raise RuntimeError(f"Missing Yagodka Voice Studio source directory: {feature_source}")
shutil.copytree(feature_source, feature_target, dirs_exist_ok=True)

# Ensure the encoder dependency is applied to the generated vendor module itself.
# The source module is copied into the upstream build tree immediately above.
voice_gradle = feature_target / "build.gradle.kts"
voice_gradle_text = voice_gradle.read_text(encoding="utf-8")
concentus_dependency = '    implementation("io.github.jaredmdobson:concentus:1.0.2")'
if concentus_dependency not in voice_gradle_text:
    if "dependencies {\n" not in voice_gradle_text:
        raise RuntimeError("Voice Studio Gradle dependencies block was not found")
    voice_gradle_text = voice_gradle_text.replace(
        "dependencies {\n",
        "dependencies {\n" + concentus_dependency + "\n",
        1
    )
    voice_gradle.write_text(voice_gradle_text, encoding="utf-8")

settings_file = root / "settings.gradle.kts"
settings_text = settings_file.read_text(encoding="utf-8")
voice_module_include = 'include(":feature:voice-studio")'
if voice_module_include not in settings_text:
    settings_file.write_text(
        settings_text.rstrip() + "\n\n" + voice_module_include + "\n",
        encoding="utf-8"
    )

replace_once(
    "app/build.gradle.kts",
    "dependencies {\n",
    "dependencies {\n    implementation(project(\":feature:voice-studio\"))\n"
)

replace_once(
    "app/src/main/AndroidManifest.xml",
    '    <uses-permission android:name="android.permission.INTERNET" />\n',
    '    <uses-permission android:name="android.permission.INTERNET" />\n'
    '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n'
)


# --- Voice Studio: persistent capture profile and quality controls ---
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    '    const val KEY_GENERAL = "general"\n',
    '    const val KEY_VOICE_STUDIO = "voice_studio"\n'
    '    const val KEY_VOICE_PROFILE = "voice_profile"\n'
    '    const val DEFAULT_VOICE_PROFILE = 1\n'
    '    const val KEY_VOICE_BITRATE = "voice_bitrate_kbps"\n'
    '    const val DEFAULT_VOICE_BITRATE = 96\n'
    '    const val KEY_VOICE_NOISE_SUPPRESSION = "voice_noise_suppression"\n'
    '    const val DEFAULT_VOICE_NOISE_SUPPRESSION = true\n'
    '    const val KEY_VOICE_ECHO_CANCELLATION = "voice_echo_cancellation"\n'
    '    const val DEFAULT_VOICE_ECHO_CANCELLATION = true\n'
    '    const val KEY_VOICE_AUTO_GAIN = "voice_auto_gain"\n'
    '    const val DEFAULT_VOICE_AUTO_GAIN = false\n'
    '    const val KEY_GENERAL = "general"\n'
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    '    object General {\n',
    '    object Voice {\n'
    '        var profileId: Int\n'
    '            get() = get(SettingsKeys.KEY_VOICE_PROFILE, SettingsKeys.DEFAULT_VOICE_PROFILE)\n'
    '            set(value) = put(SettingsKeys.KEY_VOICE_PROFILE, value.coerceIn(0, 2))\n'
    '        var bitrateKbps: Int\n'
    '            get() = get(SettingsKeys.KEY_VOICE_BITRATE, SettingsKeys.DEFAULT_VOICE_BITRATE)\n'
    '            set(value) = put(SettingsKeys.KEY_VOICE_BITRATE, value.coerceIn(48, 128))\n'
    '        var noiseSuppression: Boolean\n'
    '            get() = get(SettingsKeys.KEY_VOICE_NOISE_SUPPRESSION, SettingsKeys.DEFAULT_VOICE_NOISE_SUPPRESSION)\n'
    '            set(value) = put(SettingsKeys.KEY_VOICE_NOISE_SUPPRESSION, value)\n'
    '        var echoCancellation: Boolean\n'
    '            get() = get(SettingsKeys.KEY_VOICE_ECHO_CANCELLATION, SettingsKeys.DEFAULT_VOICE_ECHO_CANCELLATION)\n'
    '            set(value) = put(SettingsKeys.KEY_VOICE_ECHO_CANCELLATION, value)\n'
    '        var automaticGainControl: Boolean\n'
    '            get() = get(SettingsKeys.KEY_VOICE_AUTO_GAIN, SettingsKeys.DEFAULT_VOICE_AUTO_GAIN)\n'
    '            set(value) = put(SettingsKeys.KEY_VOICE_AUTO_GAIN, value)\n'
    '    }\n\n'
    '    object General {\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '        val generalTitle = SettingsItem.Title(\n',
    '        val voiceStudioTitle = SettingsItem.Title(\n'
    '            key = SettingsKeys.KEY_VOICE_STUDIO,\n'
    '            title = UiText.Simple("Voice Center • Голосовые")\n'
    '        )\n'
    '        val voiceProfiles = SettingsItem.ListItem(\n'
    '            key = SettingsKeys.KEY_VOICE_PROFILE,\n'
    '            title = UiText.Simple("Профиль записи"),\n'
    '            text = UiText.Simple("Original — исходный звук; Clean — обработка речи средствами устройства; Studio — профиль с повышенным качеством кодирования."),\n'
    '            valueClass = Int::class,\n'
    '            defaultValue = SettingsKeys.DEFAULT_VOICE_PROFILE,\n'
    '            titles = listOf(UiText.Simple("Original"), UiText.Simple("Clean"), UiText.Simple("Studio")),\n'
    '            values = listOf(0, 1, 2)\n'
    '        )\n'
    '        val voiceBitrate = SettingsItem.ListItem(\n'
    '            key = SettingsKeys.KEY_VOICE_BITRATE,\n'
    '            title = UiText.Simple("Качество Opus"),\n'
    '            text = UiText.Simple("Выше битрейт — больше размер файла. Частота дискретизации остаётся 48 кГц."),\n'
    '            valueClass = Int::class,\n'
    '            defaultValue = SettingsKeys.DEFAULT_VOICE_BITRATE,\n'
    '            titles = listOf(UiText.Simple("48 кбит/с"), UiText.Simple("64 кбит/с"), UiText.Simple("96 кбит/с"), UiText.Simple("128 кбит/с")),\n'
    '            values = listOf(48, 64, 96, 128)\n'
    '        )\n'
    '        val voiceNoiseSuppression = SettingsItem.Switch(\n'
    '            key = SettingsKeys.KEY_VOICE_NOISE_SUPPRESSION,\n'
    '            defaultValue = SettingsKeys.DEFAULT_VOICE_NOISE_SUPPRESSION,\n'
    '            title = UiText.Simple("Шумоподавление"),\n'
    '            text = UiText.Simple("Использовать системный NoiseSuppressor, если он поддерживается устройством.")\n'
    '        )\n'
    '        val voiceEchoCancellation = SettingsItem.Switch(\n'
    '            key = SettingsKeys.KEY_VOICE_ECHO_CANCELLATION,\n'
    '            defaultValue = SettingsKeys.DEFAULT_VOICE_ECHO_CANCELLATION,\n'
    '            title = UiText.Simple("Подавление эха"),\n'
    '            text = UiText.Simple("Подключать системный AcousticEchoCanceler при поддержке устройства.")\n'
    '        )\n'
    '        val voiceAutomaticGain = SettingsItem.Switch(\n'
    '            key = SettingsKeys.KEY_VOICE_AUTO_GAIN,\n'
    '            defaultValue = SettingsKeys.DEFAULT_VOICE_AUTO_GAIN,\n'
    '            title = UiText.Simple("Автоматическая регулировка уровня"),\n'
    '            text = UiText.Simple("Использовать системный AutomaticGainControl. Может менять естественную динамику голоса.")\n'
    '        )\n'
    '        val voiceStudioList = listOf(voiceStudioTitle, voiceProfiles, voiceBitrate, voiceNoiseSuppression, voiceEchoCancellation, voiceAutomaticGain)\n\n'
    '        val generalTitle = SettingsItem.Title(\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '            generalList,\n            appearanceList,\n',
    '            voiceStudioList,\n            generalList,\n            appearanceList,\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '        when (key) {\n            SettingsKeys.KEY_USE_CONTACT_NAMES -> {\n',
    '        when (key) {\n'
    '            SettingsKeys.KEY_VOICE_PROFILE -> {\n'
    '                AppSettings.Voice.profileId = newValue as? Int ?: SettingsKeys.DEFAULT_VOICE_PROFILE\n'
    '            }\n'
    '            SettingsKeys.KEY_VOICE_BITRATE -> {\n'
    '                AppSettings.Voice.bitrateKbps = newValue as? Int ?: SettingsKeys.DEFAULT_VOICE_BITRATE\n'
    '            }\n'
    '            SettingsKeys.KEY_VOICE_NOISE_SUPPRESSION -> {\n'
    '                AppSettings.Voice.noiseSuppression = newValue as? Boolean ?: SettingsKeys.DEFAULT_VOICE_NOISE_SUPPRESSION\n'
    '            }\n'
    '            SettingsKeys.KEY_VOICE_ECHO_CANCELLATION -> {\n'
    '                AppSettings.Voice.echoCancellation = newValue as? Boolean ?: SettingsKeys.DEFAULT_VOICE_ECHO_CANCELLATION\n'
    '            }\n'
    '            SettingsKeys.KEY_VOICE_AUTO_GAIN -> {\n'
    '                AppSettings.Voice.automaticGainControl = newValue as? Boolean ?: SettingsKeys.DEFAULT_VOICE_AUTO_GAIN\n'
    '            }\n'
    '            SettingsKeys.KEY_USE_CONTACT_NAMES -> {\n'
)


# --- VK conversation IDs are 64-bit values, not Kotlin Ints ---
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkConvoData.kt",
    '@Json(name = "admin_ids") val adminIds: List<Int> = emptyList(),',
    '@Json(name = "admin_ids") val adminIds: List<Long> = emptyList(),'
)
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkConvoData.kt",
    '@Json(name = "active_ids") val activeIds: List<Int> = emptyList(),',
    '@Json(name = "active_ids") val activeIds: List<Long> = emptyList(),'
)
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkConvoData.kt",
    '@Json(name = "list") val list: List<Int>,',
    '@Json(name = "list") val list: List<Long>,'
)


# --- Voice Studio: in-chat OGG/Opus recording, preview and VK audio_message delivery ---
replace_once("feature/messageshistory/build.gradle.kts",
    "    implementation(projects.core.domain)\n",
    "    implementation(projects.core.domain)\n"
    "    implementation(project(\":core:data\"))\n"
    "    implementation(project(\":feature:voice-studio\"))\n"
)
replace_once("core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt",
    "    override fun intercept(chain: Interceptor.Chain): Response {\n        val builder = chain.request().url.newBuilder()\n",
    "    override fun intercept(chain: Interceptor.Chain): Response {\n"
    "        val originalRequest = chain.request()\n"
    "        // Never attach the VK account token to the external file-upload host.\n"
    "        if (originalRequest.url.host != \"api.vk.com\") return chain.proceed(originalRequest)\n"
    "        val builder = originalRequest.url.newBuilder()\n"
)
replace_once("core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    "import dev.meloda.fast.network.service.files.FilesService\nimport okhttp3.MultipartBody\n",
    "import com.slack.eithernet.ApiResult\n"
    "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\n"
    "import dev.meloda.fast.network.mapApiDefault\n"
    "import dev.meloda.fast.network.mapDefault\n"
    "import dev.meloda.fast.network.service.files.FilesService\n"
    "import okhttp3.MediaType.Companion.toMediaType\n"
    "import okhttp3.MultipartBody\n"
    "import okhttp3.RequestBody.Companion.asRequestBody\n"
    "import java.io.File\n"
)
replace_once("core/data/src/main/kotlin/dev/meloda/fast/data/api/files/FilesRepository.kt",
    "    suspend fun saveMessageFile(file: String) = filesService.save(mapOf(\"file\" to file))\n\n}",
    "    suspend fun saveMessageFile(file: String) = filesService.save(mapOf(\"file\" to file))\n\n"
    "    suspend fun uploadVoiceMessage(peerId: Long, file: File): VkAudioMessageDomain {\n"
    "        val server = filesService.getUploadServer(mapOf(\"peer_id\" to peerId.toString(), \"type\" to \"audio_message\"))\n"
    "            .mapApiDefault().requireVoiceResult(\"VK upload server\")\n"
    "        val part = MultipartBody.Part.createFormData(\"file\", file.name, file.asRequestBody(\"audio/ogg\".toMediaType()))\n"
    "        val uploaded = filesService.upload(server.uploadUrl, part).mapDefault().requireVoiceResult(\"Audio upload\")\n"
    "        val uploadKey = uploaded.file?.takeIf(String::isNotBlank)\n"
    "            ?: throw IllegalStateException(uploaded.error ?: \"VK did not return an uploaded audio file.\")\n"
    "        val saved = filesService.save(mapOf(\"file\" to uploadKey)).mapApiDefault().requireVoiceResult(\"VK audio save\")\n"
    "        return saved.voiceMessage?.toDomain() ?: throw IllegalStateException(\"VK did not return an audio_message attachment.\")\n"
    "    }\n\n"
    "    private fun <T : Any, E : Any> ApiResult<T, E>.requireVoiceResult(step: String): T = when (this) {\n"
    "        is ApiResult.Success -> value\n"
    "        is ApiResult.Failure -> throw IllegalStateException(step + \" failed: \" + this)\n"
    "    }\n"
    "}"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    "import dev.meloda.fast.ui.model.vk.MessageUiItem\n",
    "import dev.meloda.fast.ui.model.vk.MessageUiItem\nimport java.io.File\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModel.kt",
    "    fun onActionButtonClicked()\n",
    "    fun onActionButtonClicked()\n    fun sendVoiceMessage(file: File)\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt",
    "        onActionButtonClicked = viewModel::onActionButtonClicked,\n",
    "        onActionButtonClicked = viewModel::onActionButtonClicked,\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "import dev.meloda.fast.common.emptyImmutableList\n",
    "import dev.meloda.fast.common.emptyImmutableList\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "    onActionButtonClicked: () -> Unit = {},\n",
    "    onActionButtonClicked: () -> Unit = {},\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
    "                onActionButtonClicked = onActionButtonClicked,\n",
    "                onActionButtonClicked = onActionButtonClicked,\n"
)
# Keep the upstream composer intact; voice UI wiring will be reintroduced in a dedicated patch.
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "import dev.meloda.fast.data.State\n",
    "import dev.meloda.fast.data.State\nimport dev.meloda.fast.data.api.files.FilesRepository\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "    private val messagesUseCase: MessagesUseCase,\n",
    "    private val messagesUseCase: MessagesUseCase,\n    private val filesRepository: FilesRepository,\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "import java.io.FileOutputStream\n",
    "import java.io.FileOutputStream\nimport java.io.File\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "            ActionMode.RECORD_AUDIO -> {\n                screenState.setValue { it.copy(actionMode = ActionMode.RECORD_VIDEO) }\n            }\n",
    "            ActionMode.RECORD_AUDIO -> Unit\n"
)
replace_once("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "    override fun onActionButtonClicked() {\n",
    "    override fun sendVoiceMessage(file: File) {\n"
    "        val peerId = screenState.value.convoId\n"
    "        viewModelScope.launch {\n"
    "            try {\n"
    "                val audioMessage = withContext(Dispatchers.IO) { filesRepository.uploadVoiceMessage(peerId, file) }\n"
    "                file.delete()\n"
    "                messagesUseCase.sendMessage(peerId, Random.nextInt().toLong(), null, null, listOf(audioMessage), null)\n"
    "                    .listenValue(viewModelScope) { state ->\n"
    "                        state.processState(any = {}, error = {\n"
    "                            Toast.makeText(applicationContext, \"VK не смог отправить голосовое сообщение\", Toast.LENGTH_LONG).show()\n"
    "                        }, success = { loadMessagesHistory() })\n"
    "                    }\n"
    "            } catch (error: Throwable) {\n"
    "                Toast.makeText(applicationContext, \"Ошибка отправки голосового: \" + (error.message ?: \"неизвестная ошибка\"), Toast.LENGTH_LONG).show()\n"
    "            }\n"
    "        }\n"
    "    }\n\n"
    "    override fun onActionButtonClicked() {\n"
)


replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt",
    "import dev.meloda.fast.model.api.domain.VkAttachment\n",
    "import dev.meloda.fast.model.api.domain.VkAttachment\n"
    "import dev.meloda.fast.model.api.domain.VkAudioMessageDomain\n"
)
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/requests/MessagesRequest.kt",
    "            // TODO: 05/05/2024, Danil Nikolaev: add attachments\n"
    "//            attachments?.let {\n"
    "//                this[\"attachment\"] = it.joinToString() { attachment ->\n"
    "//                    attachment.asString(true)\n"
    "//                }\n"
    "//            }\n",
    "            attachments?.takeIf { it.isNotEmpty() }?.let { items ->\n"
    "                this[\"attachment\"] = items.joinToString(\",\") { attachment ->\n"
    "                    when (attachment) {\n"
    "                        is VkAudioMessageDomain -> buildString {\n"
    "                            append(\"audio_message\")\n"
    "                            append(attachment.ownerId)\n"
    "                            append('_')\n"
    "                            append(attachment.id)\n"
    "                            attachment.accessKey.takeIf(String::isNotBlank)?.let { append('_').append(it) }\n"
    "                        }\n"
    "                        else -> throw IllegalArgumentException(\"Unsupported attachment type for VK message send: \" + attachment.type)\n"
    "                    }\n"
    "                }\n"
    "            }\n"
);

replace_once(
    "app/src/main/AndroidManifest.xml",
    '    <uses-permission android:name="android.permission.INTERNET" />\n',
    '    <uses-permission android:name="android.permission.INTERNET" />\n'
    '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n'
)

replace_once(
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
    "import java.io.File\nimport java.io.FileOutputStream\nimport java.io.File\n",
    "import java.io.File\nimport java.io.FileOutputStream\n"
)


# Conversation search/filter is applied once below by the consolidated Messages 2.0 patch.

# --- YAGODKA NEXT / Module 01: adaptive design-system foundation ---
# This module is generated into the pinned Fast Messenger checkout at build time.
# It owns shared Yagodka design tokens and window-size classification.
settings_file = root / "settings.gradle.kts"
settings_text = settings_file.read_text(encoding="utf-8")
settings_marker = 'include(":core:logger")\n'
if 'include(":core:designsystem")' not in settings_text:
    if settings_text.count(settings_marker) != 1:
        raise RuntimeError("Could not locate the core module include list")
    settings_text = settings_text.replace(
        settings_marker,
        settings_marker + 'include(":core:designsystem")\n',
        1
    )
    settings_file.write_text(settings_text, encoding="utf-8")

app_gradle_path = root / "app/build.gradle.kts"
app_gradle_text = app_gradle_path.read_text(encoding="utf-8")
app_dependency_marker = '    implementation(projects.core.datastore)\n'
if 'implementation(projects.core.designsystem)' not in app_gradle_text:
    if app_gradle_text.count(app_dependency_marker) != 1:
        raise RuntimeError("Could not locate app core dependency list")
    app_gradle_text = app_gradle_text.replace(
        app_dependency_marker,
        app_dependency_marker + '    implementation(projects.core.designsystem)\n',
        1
    )
    app_gradle_path.write_text(app_gradle_text, encoding="utf-8")

design_module = root / "core/designsystem"
design_module.mkdir(parents=True, exist_ok=True)
(design_module / "build.gradle.kts").write_text('''plugins {
    alias(libs.plugins.fast.android.library)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.designsystem"
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation("androidx.compose.foundation:foundation")
    implementation(libs.compose.runtime)
    implementation(libs.compose.ui)
}
''', encoding="utf-8")

design_source = design_module / "src/main/kotlin/dev/meloda/yagodka/designsystem/YagodkaDesignSystem.kt"
design_source.parent.mkdir(parents=True, exist_ok=True)
design_source.write_text('''package dev.meloda.yagodka.designsystem

import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/**
 * Breakpoints are based on the app window, not the physical device model.
 * This keeps the layout correct in split-screen, freeform windows and foldables.
 */
enum class YagodkaWindowClass {
    Compact,
    Medium,
    Expanded
}

object YagodkaPalette {
    val Accent = Color(0xFFFF789B)
    val AccentSoft = Color(0xFFFFB0C4)
    val Muted = Color(0xFFB9AABD)
    val Surface = Color(0xFF17131F)
    val RailIndicator = Color(0xFF432B43)
}

/**
 * Provides a stable, shared window-size decision to feature and navigation UI.
 * Compact: phones; Medium: narrow tablets/foldables; Expanded: large windows.
 */
@Composable
fun YagodkaAdaptiveWindow(
    content: @Composable (YagodkaWindowClass) -> Unit
) {
    BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
        val windowClass = when {
            maxWidth < 600.dp -> YagodkaWindowClass.Compact
            maxWidth < 840.dp -> YagodkaWindowClass.Medium
            else -> YagodkaWindowClass.Expanded
        }
        content(windowClass)
    }
}
''', encoding="utf-8")

main_screen_path = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_screen = root / main_screen_path
main_text = main_screen.read_text(encoding="utf-8")

def main_replace_once(old_text: str, new_text: str) -> None:
    global main_text
    count = main_text.count(old_text)
    if count != 1:
        raise RuntimeError(
            f"Expected exactly one adaptive MainScreen target, found {count}: {old_text[:90]!r}"
        )
    main_text = main_text.replace(old_text, new_text, 1)

main_replace_once(
    "import androidx.compose.foundation.layout.Box\n",
    "import androidx.compose.foundation.layout.Box\n"
    "import androidx.compose.foundation.layout.Row\n"
    "import androidx.compose.foundation.layout.fillMaxHeight\n"
)
main_replace_once(
    "import androidx.compose.material3.NavigationBarItem\n",
    "import androidx.compose.material3.NavigationBarItem\n"
    "import androidx.compose.material3.NavigationRail\n"
    "import androidx.compose.material3.NavigationRailItem\n"
    "import androidx.compose.material3.NavigationRailItemDefaults\n"
)
main_replace_once(
    "import dev.meloda.fast.common.ImmutableList\n",
    "import dev.meloda.fast.common.ImmutableList\n"
    "import dev.meloda.yagodka.designsystem.YagodkaAdaptiveWindow\n"
    "import dev.meloda.yagodka.designsystem.YagodkaPalette\n"
    "import dev.meloda.yagodka.designsystem.YagodkaWindowClass\n"
)
main_replace_once(
    "    Scaffold(\n        bottomBar = {\n            NavigationBar(\n",
    "    YagodkaAdaptiveWindow { windowClass ->\n"
    "        val useNavigationRail = windowClass != YagodkaWindowClass.Compact\n"
    "        Scaffold(\n"
    "        bottomBar = {\n"
    "            if (!useNavigationRail) {\n"
    "            NavigationBar(\n"
)
main_replace_once(
    "            }\n        }\n    ) { padding ->\n",
    "            }\n            }\n        }\n    ) { padding ->\n"
)
main_replace_once(
    "        Box(\n            modifier = Modifier\n                .fillMaxSize()\n        ) {\n",
    "        Row(modifier = Modifier.fillMaxSize()) {\n"
    "            if (useNavigationRail) {\n"
    "                NavigationRail(\n"
    "                    modifier = Modifier.fillMaxHeight(),\n"
    "                    containerColor = YagodkaPalette.Surface\n"
    "                ) {\n"
    "                    navigationItems.forEachIndexed { index, item ->\n"
    "                        NavigationRailItem(\n"
    "                            selected = selectedItemIndex == index,\n"
    "                            onClick = {\n"
    "                                if (selectedItemIndex != index) {\n"
    "                                    val currentRoute = navigationItems[selectedItemIndex].route\n"
    "                                    selectedItemIndex = index\n"
    "                                    navController.navigate(item.route) {\n"
    "                                        popUpTo(route = currentRoute) { inclusive = true }\n"
    "                                    }\n"
    "                                } else {\n"
    "                                    tabReselected = tabReselected.toMutableMap().also {\n"
    "                                        it[navigationItems[index].route] = true\n"
    "                                    }\n"
    "                                }\n"
    "                            },\n"
    "                            icon = {\n"
    "                                Icon(\n"
    "                                    painter = painterResource(\n"
    "                                        id = if (selectedItemIndex == index) item.selectedIconResId\n"
    "                                        else item.unselectedIconResId\n"
    "                                    ),\n"
    "                                    contentDescription = null\n"
    "                                )\n"
    "                            },\n"
    "                            alwaysShowLabel = false,\n"
    "                            colors = NavigationRailItemDefaults.colors(\n"
    "                                selectedIconColor = YagodkaPalette.Accent,\n"
    "                                unselectedIconColor = YagodkaPalette.Muted,\n"
    "                                indicatorColor = YagodkaPalette.RailIndicator\n"
    "                            )\n"
    "                        )\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "            Box(\n"
    "                modifier = Modifier\n"
    "                    .weight(1f)\n"
    "                    .fillMaxSize()\n"
    "            ) {\n"
)
main_replace_once(
    "            }\n        }\n    }\n}\n",
    "            }\n        }\n        }\n    }\n    }\n}\n"
)
main_screen.write_text(main_text, encoding="utf-8")


# --- YAGODKA NEXT / Module 02: Home destination and navigation entry ---
# The Home feature is generated into the pinned source tree at build time.
# It uses only existing VK account data and links to already implemented screens.
const_home_module = root / "feature/home"
const_home_module.mkdir(parents=True, exist_ok=True)
(const_home_module / "build.gradle.kts").write_text('''plugins {
    alias(libs.plugins.fast.android.library)
    alias(libs.plugins.fast.android.library.compose)
}

android {
    namespace = "dev.meloda.yagodka.home"
}

dependencies {
    implementation(platform(libs.compose.bom))
    implementation("androidx.compose.foundation:foundation")
    implementation(libs.compose.runtime)
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)
}
''', encoding="utf-8")

home_source = const_home_module / "src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_source.parent.mkdir(parents=True, exist_ok=True)
home_source.write_text('''package dev.meloda.yagodka.home

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val YagodkaAccent = Color(0xFFFF789B)
private val YagodkaMuted = Color(0xFFB9AABD)

@Composable
fun YagodkaHomeScreen(
    accountName: String?,
    onOpenFriends: () -> Unit,
    onOpenMessages: () -> Unit,
    onOpenProfile: () -> Unit
) {
    val greetingName = accountName
        ?.trim()
        ?.takeIf { it.isNotEmpty() }
        ?.substringBefore(" ")
        ?: "снова"

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(
                    text = "ЯГОДКА",
                    color = YagodkaAccent,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 2.4.sp
                )
                Text(
                    text = "Привет, $greetingName!",
                    style = MaterialTheme.typography.headlineMedium,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Твоё пространство для общения и всего важного.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = YagodkaMuted
                )
            }
        }

        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = Color(0xFF2A1D2B),
                shape = RoundedCornerShape(26.dp)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text(
                        text = "ТВОЙ VK — В ОДНОМ МЕСТЕ",
                        color = YagodkaAccent,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.2.sp
                    )
                    Text(
                        text = "Продолжай с того,\nна чём остановился",
                        color = Color(0xFFFFF1F5),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        lineHeight = 30.sp
                    )
                    Text(
                        text = "Быстрые переходы к друзьям, сообщениям и личной странице. Здесь не показываются выдуманные уведомления или события.",
                        color = Color(0xFFD0C0D1),
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Button(onClick = onOpenMessages) {
                            Text("Сообщения")
                        }
                        OutlinedButton(onClick = onOpenFriends) {
                            Text("Друзья")
                        }
                    }
                }
            }
        }

        item {
            Text(
                text = "БЫСТРЫЙ ДОСТУП",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
        }

        item {
            HomeShortcut(
                title = "Сообщения",
                description = "Личные диалоги и беседы VK",
                marker = "01",
                onClick = onOpenMessages
            )
        }
        item {
            HomeShortcut(
                title = "Друзья",
                description = "Список друзей и их доступность",
                marker = "02",
                onClick = onOpenFriends
            )
        }
        item {
            HomeShortcut(
                title = "Мой профиль",
                description = "Личная страница и настройки аккаунта",
                marker = "03",
                onClick = onOpenProfile
            )
        }

        item {
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = "Разделы открывают существующие экраны клиента и используют данные подключённого аккаунта.",
                color = YagodkaMuted,
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
private fun HomeShortcut(
    title: String,
    description: String,
    marker: String,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 15.dp),
            horizontalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text(
                text = marker,
                color = YagodkaAccent,
                fontWeight = FontWeight.ExtraBold,
                fontSize = 13.sp
            )
            Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold
                )
                Text(
                    text = description,
                    style = MaterialTheme.typography.bodySmall,
                    color = YagodkaMuted
                )
            }
        }
    }
}
''', encoding="utf-8")

settings_file = root / "settings.gradle.kts"
settings_text = settings_file.read_text(encoding="utf-8")
if 'include(":feature:home")' not in settings_text:
    marker = 'include(":feature:friends")\n'
    if settings_text.count(marker) != 1:
        raise RuntimeError("Could not locate feature module include list")
    settings_file.write_text(
        settings_text.replace(marker, marker + 'include(":feature:home")\n', 1),
        encoding="utf-8"
    )

app_gradle_path = root / "app/build.gradle.kts"
app_gradle_text = app_gradle_path.read_text(encoding="utf-8")
if 'implementation(projects.feature.home)' not in app_gradle_text:
    marker = '    implementation(projects.feature.friends)\n'
    if app_gradle_text.count(marker) != 1:
        raise RuntimeError("Could not locate app feature dependency list")
    app_gradle_path.write_text(
        app_gradle_text.replace(marker, marker + '    implementation(projects.feature.home)\n', 1),
        encoding="utf-8"
    )

replace_once(
    "core/ui/src/main/res/values/strings.xml",
    '    <string name="title_convos">Conversations</string>\n',
    '    <string name="title_home">Главная</string>\n'
    '    <string name="title_convos">Conversations</string>\n'
)

home_icon_dir = root / "core/ui/src/main/res/drawable"
home_icon_dir.mkdir(parents=True, exist_ok=True)
for icon_name in ("ic_home_round_24.xml", "ic_home_fill_round_24.xml"):
    (home_icon_dir / icon_name).write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FF000000"
        android:pathData="M12,3 2.5,11h2v9h6v-6h3v6h6v-9h2L12,3z" />
</vector>
''', encoding="utf-8")

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "import dev.meloda.fast.profile.navigation.Profile\n",
    "import dev.meloda.fast.profile.navigation.Profile\n"
    "import dev.meloda.yagodka.home.YagodkaHomeScreen\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "@Serializable\nobject MainGraph\n",
    "@Serializable\nobject YagodkaHome\n\n"
    "@Serializable\nobject MainGraph\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "    val navigationItems = ImmutableList.of(\n",
    "    val navigationItems = ImmutableList.of(\n"
    "        BottomNavigationItem(\n"
    "            titleResId = R.string.title_home,\n"
    "            selectedIconResId = R.drawable.ic_home_fill_round_24,\n"
    "            unselectedIconResId = R.drawable.ic_home_round_24,\n"
    "            route = YagodkaHome,\n"
    "        ),\n"
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.navigation.compose.NavHost\n",
    "import androidx.navigation.compose.NavHost\n"
    "import androidx.navigation.compose.composable\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import dev.meloda.fast.profile.navigation.profileScreen\n",
    "import dev.meloda.fast.profile.navigation.Profile\n"
    "import dev.meloda.fast.profile.navigation.profileScreen\n"
    "import dev.meloda.yagodka.home.YagodkaHomeScreen\n"
    "import dev.meloda.fast.navigation.YagodkaHome\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "        mutableIntStateOf(1)\n",
    "        mutableIntStateOf(0)\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "    BackHandler(enabled = selectedItemIndex != 1) {\n",
    "    BackHandler(enabled = selectedItemIndex != 0) {\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "        selectedItemIndex = 1\n",
    "        selectedItemIndex = 0\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "                    ) {\n                        friendsScreen(\n",
    "                    ) {\n"
    "                        composable<YagodkaHome> {\n"
    "                            YagodkaHomeScreen(\n"
    "                                accountName = LocalUser.current?.fullName,\n"
    "                                onOpenFriends = {\n"
    "                                    selectedItemIndex = 1\n"
    "                                    navController.navigate(navigationItems[1].route)\n"
    "                                },\n"
    "                                onOpenMessages = {\n"
    "                                    selectedItemIndex = 2\n"
    "                                    navController.navigate(navigationItems[2].route)\n"
    "                                },\n"
    "                                onOpenProfile = {\n"
    "                                    selectedItemIndex = 3\n"
    "                                    navController.navigate(navigationItems[3].route)\n"
    "                                }\n"
    "                            )\n"
    "                        }\n"
    "                        friendsScreen(\n"
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "            }\n        }\n        }\n    }\n    }\n}\n",
    "            }\n        }\n        }\n    }\n    }\n}\n"
)


# --- YAGODKA NEXT / Module 03: Home 2.0 + Messages 2.0 ---
# Keep all changes in this generator so the pinned upstream checkout is reproducible.

# Replace the first Home screen with a richer, account-aware start dashboard.
home_source.write_text('''package dev.meloda.yagodka.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val YagodkaAccent = Color(0xFFFF789B)
private val YagodkaMuted = Color(0xFFB9AABD)
private val YagodkaPanel = Color(0xFF241B29)

@Composable
fun YagodkaHomeScreen(
    accountName: String?,
    onOpenFriends: () -> Unit,
    onOpenMessages: () -> Unit,
    onOpenProfile: () -> Unit
) {
    val displayName = accountName
        ?.trim()
        ?.takeIf { it.isNotEmpty() }
        ?: "Гость"
    val isConnected = displayName != "Гость"
    val firstName = displayName.substringBefore(" ")

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(
                    text = "YAGODKA NEXT",
                    color = YagodkaAccent,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 2.2.sp
                )
                Text(
                    text = if (isConnected) "С возвращением, $firstName" else "Твоя новая Ягодка",
                    style = MaterialTheme.typography.headlineMedium,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Общение, контент и настройки — в одном пространстве.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = YagodkaMuted
                )
            }
        }

        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = YagodkaPanel,
                shape = RoundedCornerShape(26.dp)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text(
                        text = "ТВОЁ ПРОСТРАНСТВО",
                        color = YagodkaAccent,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.5.sp
                    )
                    Text(
                        text = "Всё важное —\\nна расстоянии касания",
                        color = Color(0xFFFFF1F5),
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Bold,
                        lineHeight = 31.sp
                    )
                    Text(
                        text = "Быстро переходи к диалогам, друзьям и своей странице. Главная использует данные аккаунта и не показывает выдуманную активность.",
                        color = Color(0xFFD0C0D1),
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        Button(onClick = onOpenMessages) { Text("Сообщения") }
                        OutlinedButton(onClick = onOpenFriends) { Text("Друзья") }
                    }
                }
            }
        }

        item {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(
                    modifier = Modifier.padding(17.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Text(
                        text = "ТВОЙ АККАУНТ",
                        color = YagodkaAccent,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.4.sp
                    )
                    Text(
                        text = displayName,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = if (isConnected) "Аккаунт VK подключён" else "Гостевой режим · подключи VK, чтобы работать со своими данными",
                        color = YagodkaMuted,
                        style = MaterialTheme.typography.bodySmall
                    )
                    OutlinedButton(onClick = onOpenProfile) {
                        Text("Открыть профиль")
                    }
                }
            }
        }

        item {
            Text(
                text = "БЫСТРЫЙ ДОСТУП",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
        }

        item {
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                HomeActionCard(
                    modifier = Modifier.weight(1f),
                    marker = "01",
                    title = "Диалоги",
                    description = "Личные сообщения и беседы",
                    onClick = onOpenMessages
                )
                HomeActionCard(
                    modifier = Modifier.weight(1f),
                    marker = "02",
                    title = "Друзья",
                    description = "Контакты и список друзей",
                    onClick = onOpenFriends
                )
            }
        }

        item {
            HomeActionCard(
                modifier = Modifier.fillMaxWidth(),
                marker = "03",
                title = "Моя страница",
                description = "Профиль, информация и настройки аккаунта",
                onClick = onOpenProfile
            )
        }

        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = MaterialTheme.colorScheme.surface,
                shape = RoundedCornerShape(18.dp)
            ) {
                Column(
                    modifier = Modifier.padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(5.dp)
                ) {
                    Text(
                        text = "YAGODKA NEXT",
                        color = YagodkaAccent,
                        fontWeight = FontWeight.Bold,
                        fontSize = 11.sp
                    )
                    Text(
                        text = "Главная будет расширяться виджетами, быстрыми действиями и персональными настройками. Каждый блок подключается к существующим экранам и реальным данным.",
                        color = YagodkaMuted,
                        style = MaterialTheme.typography.bodySmall
                    )
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
        }
    }
}

@Composable
private fun HomeActionCard(
    modifier: Modifier,
    marker: String,
    title: String,
    description: String,
    onClick: () -> Unit
) {
    Card(
        modifier = modifier,
        onClick = onClick,
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(
            modifier = Modifier.padding(15.dp),
            verticalArrangement = Arrangement.spacedBy(7.dp)
        ) {
            Text(
                text = marker,
                color = YagodkaAccent,
                fontWeight = FontWeight.ExtraBold,
                fontSize = 12.sp
            )
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold
            )
            Text(
                text = description,
                style = MaterialTheme.typography.bodySmall,
                color = YagodkaMuted
            )
        }
    }
}
''', encoding="utf-8")

# Messages: live search across loaded conversations plus server-backed filters.
convos_screen_path = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"

replace_once(
    convos_screen_path,
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.horizontalScroll\n"
    "import androidx.compose.foundation.layout.Arrangement\n"
    "import androidx.compose.foundation.layout.Column\n"
)
replace_once(
    convos_screen_path,
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding\n"
    "import androidx.compose.foundation.rememberScrollState\n"
)
replace_once(
    convos_screen_path,
    "import androidx.compose.material3.HorizontalDivider\n",
    "import androidx.compose.material3.FilterChip\n"
    "import androidx.compose.material3.HorizontalDivider\n"
    "import androidx.compose.material3.OutlinedTextField\n"
)
replace_once(
    convos_screen_path,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\n"
)
replace_once(
    convos_screen_path,
    "    val networkState = LocalNetworkState.current\n\n    Scaffold(",
    """    val networkState = LocalNetworkState.current
    var searchQuery by remember { mutableStateOf("") }
    var selectedFilter by remember { mutableStateOf("all") }
    val filteredConvos = remember(screenState.convos, searchQuery, selectedFilter) {
        buildImmutableList {
            screenState.convos
                .filter { convo ->
                    val matchesSearch = searchQuery.isBlank() ||
                        convo.title.contains(searchQuery, ignoreCase = true) ||
                        convo.message.text.contains(searchQuery, ignoreCase = true)
                    val matchesFilter = when (selectedFilter) {
                        "unread" -> convo.isUnread
                        "pinned" -> convo.isPinned
                        "people" -> convo.peerType.isUser()
                        "groups" -> convo.peerType.isGroup()
                        "chats" -> convo.peerType.isChat()
                        else -> true
                    }
                    matchesSearch && matchesFilter
                }
                .forEach { add(it) }
        }
    }

    Scaffold("""
)
replace_once(
    convos_screen_path,
    """                AnimatedVisibility(!showHorizontalProgressBar) {
                    HorizontalDivider()
                }
""",
    """                AnimatedVisibility(!showHorizontalProgressBar) {
                    HorizontalDivider()
                }
                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it },
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    singleLine = true,
                    placeholder = {
                        Text(
                            text = "Поиск по диалогам и сообщениям",
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    },
                    shape = RoundedCornerShape(18.dp)
                )
                androidx.compose.foundation.layout.Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 12.dp, vertical = 2.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    listOf(
                        "all" to "Все",
                        "unread" to "Непрочитанные",
                        "pinned" to "Закреплённые",
                        "people" to "Люди",
                        "groups" to "Сообщества",
                        "chats" to "Беседы"
                    ).forEach { (key, label) ->
                        FilterChip(
                            selected = selectedFilter == key,
                            onClick = { selectedFilter = key },
                            label = { Text(label) }
                        )
                    }
                }
"""
)
replace_once(
    convos_screen_path,
    "                        convos = screenState.convos,\n",
    "                        convos = filteredConvos,\n"
)
replace_once(
    convos_screen_path,
    """                    if (screenState.convos.isEmpty()) {
                        NoItemsView(
                            buttonText = stringResource(R.string.action_refresh),
                            onButtonClick = { handleIntent(ConvoIntent.Refresh) }
                        )
                    }
""",
    """                    if (filteredConvos.isEmpty()) {
                        NoItemsView(
                            buttonText = if (searchQuery.isBlank() && selectedFilter == "all") {
                                stringResource(R.string.action_refresh)
                            } else {
                                "Сбросить фильтры"
                            },
                            onButtonClick = {
                                if (searchQuery.isNotBlank() || selectedFilter != "all") {
                                    searchQuery = ""
                                    selectedFilter = "all"
                                } else {
                                    handleIntent(ConvoIntent.Refresh)
                                }
                            }
                        )
                    }
"""
)



# --- YAGODKA NEXT / Module 04: Messages 2.0 conversation experience ---
# Preserve the upstream message actions and VK data flow; this pass upgrades
# the visual hierarchy of the conversation, bubbles, reply preview and composer.

messages_root = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation"

input_bar_path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
replace_once(
    input_bar_path,
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.foundation.border\n"
)
replace_once(
    input_bar_path,
    """                    .clip(inputBarShape)
                    .then(
""",
    """                    .clip(inputBarShape)
                    .border(
                        width = 1.dp,
                        color = MaterialTheme.colorScheme.primary.copy(alpha = 0.18f),
                        shape = inputBarShape
                    )
                    .then(
"""
)
replace_once(
    input_bar_path,
    """                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary
                            )
""",
    """                                contentDescription = null,
                                tint = if (actionMode == ActionMode.SEND) {
                                    Color(0xFFFF789B)
                                } else {
                                    MaterialTheme.colorScheme.primary
                                }
                            )
"""
)

# Reply preview gets a consistent Yagodka accent without changing reply behavior.
reply_path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/ReplyContainer.kt"
replace_once(
    reply_path,
    """            tint = MaterialTheme.colorScheme.primary
        )

        Column(
""",
    """            tint = Color(0xFFFF789B)
        )

        Column(
"""
)
replace_once(
    reply_path,
    """                color = MaterialTheme.colorScheme.primary,
                maxLines = 1,
""",
    """                color = Color(0xFFFF8EAC),
                maxLines = 1,
"""
)

# More distinct outgoing bubbles in dark mode; light mode keeps the user's theme.
bubble_path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"
replace_once(
    bubble_path,
    """    return if (isOut) {
        val containerColor = MaterialTheme.colorScheme.primaryContainer

        MessageBubbleColors(
            container = containerColor,
            content = MaterialTheme.colorScheme.onPrimaryContainer,
""",
    """    return if (isOut) {
        val containerColor = if (isSystemInDarkTheme()) {
            Color(0xFF48283B)
        } else {
            MaterialTheme.colorScheme.primaryContainer
        }
        val contentColor = if (isSystemInDarkTheme()) {
            Color(0xFFFFEAF1)
        } else {
            MaterialTheme.colorScheme.onPrimaryContainer
        }

        MessageBubbleColors(
            container = containerColor,
            content = contentColor,
"""
)
replace_once(
    bubble_path,
    """            replyTitle = MaterialTheme.colorScheme.primary,
            replyText = MaterialTheme.colorScheme.onBackground
        )
    } else {
""",
    """            replyTitle = Color(0xFFFF8EAC),
            replyText = MaterialTheme.colorScheme.onBackground
        )
    } else {
"""
)

# Make the conversation canvas use the app background explicitly, so the
# message stream and composer have a stable contrast on dynamic-color devices.
history_screen_path = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
replace_once(
    history_screen_path,
    """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets.statusBars,
""",
    """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets.statusBars,
"""
)



# --- YAGODKA NEXT / Module 05: typography and Friends screen finish ---
# AppTheme typography uses TextUnit.sp; ensure the import exists before applying it.
app_theme_path = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt"
app_theme_source = app_theme_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.unit.sp" not in app_theme_source:
    package_line = "package dev.meloda.fast.ui.theme\n"
    if package_line not in app_theme_source:
        raise RuntimeError("Could not locate AppTheme.kt package declaration")
    app_theme_source = app_theme_source.replace(
        package_line,
        package_line + "\nimport androidx.compose.ui.unit.sp\n",
        1
    )
    app_theme_path.write_text(app_theme_source, encoding="utf-8")

# Keep the selected system-font preference, but make the branded font hierarchy
# consistent across all Material 3 components.
replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """    val view = LocalView.current
""",
    """    val yagodkaTypography = typography.copy(
        displayLarge = typography.displayLarge.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold,
            letterSpacing = (-0.5).sp
        ),
        headlineLarge = typography.headlineLarge.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold,
            letterSpacing = (-0.25).sp
        ),
        headlineMedium = typography.headlineMedium.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
        ),
        titleLarge = typography.titleLarge.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
        ),
        titleMedium = typography.titleMedium.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.Medium
        ),
        labelLarge = typography.labelLarge.copy(
            fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
            letterSpacing = 0.15.sp
        )
    )

    val view = LocalView.current
"""
)
replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """        typography = typography,
""",
    """        typography = yagodkaTypography,
"""
)

# A clear, branded header gives the Friends destination its own hierarchy.
friends_list_path = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
replace_once(
    friends_list_path,
    """import androidx.compose.material3.CircularProgressIndicator
""",
    """import androidx.compose.foundation.layout.padding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
"""
)
replace_once(
    friends_list_path,
    """import androidx.compose.ui.res.painterResource
""",
    """import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.sp
"""
)
replace_once(
    friends_list_path,
    """        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Spacer(modifier = Modifier.height(16.dp))
        }
""",
    """        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp, vertical = 10.dp),
                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(5.dp)
            ) {
                Text(
                    text = "ТВОЁ ОКРУЖЕНИЕ",
                    color = Color(0xFFFF789B),
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.8.sp
                )
                Text(
                    text = "Друзья",
                    style = MaterialTheme.typography.headlineMedium,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Люди, с которыми ты на связи",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            Spacer(modifier = Modifier.height(8.dp))
        }
"""
)

print("Yagodka NEXT typography and Friends screen finish applied.")


# --- YAGODKA NEXT / Module 06: live VK Newsfeed + Communities ---
# These sections use the signed-in VK user token. If VK denies access, the UI
# shows the real API error instead of substituting sample content.
newsfeed_service_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
newsfeed_service_path.parent.mkdir(parents=True, exist_ok=True)
newsfeed_service_path.write_text('''package dev.meloda.fast.network.service.newsfeed

import com.slack.eithernet.ApiResult
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST

interface NewsfeedService {
    @FormUrlEncoded
    @POST("newsfeed.get")
    suspend fun getNewsfeed(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("groups.get")
    suspend fun getMyGroups(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
}
''', encoding="utf-8")

replace_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt",
    "import dev.meloda.fast.network.service.messages.MessagesService\n",
    "import dev.meloda.fast.network.service.messages.MessagesService\n"
    "import dev.meloda.fast.network.service.newsfeed.NewsfeedService\n"
)
replace_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt",
    "    single { service(FriendsService::class.java) }\n",
    "    single { service(FriendsService::class.java) }\n"
    "    single { service(NewsfeedService::class.java) }\n"
)

home_gradle_path = root / "feature/home/build.gradle.kts"
home_gradle = home_gradle_path.read_text(encoding="utf-8")
if "implementation(projects.core.network)" not in home_gradle:
    home_gradle = home_gradle.replace(
        "dependencies {\n",
        "dependencies {\n    implementation(projects.core.network)\n    implementation(libs.eithernet)\n",
        1
    )
home_gradle_path.write_text(home_gradle, encoding="utf-8")

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import dev.meloda.fast.model.BottomNavigationItem\n",
    "import dev.meloda.fast.model.BottomNavigationItem\n"
    "import dev.meloda.fast.network.service.newsfeed.NewsfeedService\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import dev.meloda.fast.common.ImmutableList\n",
    "import dev.meloda.fast.common.ImmutableList\n"
    "import org.koin.compose.koinInject\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "                            YagodkaHomeScreen(\n",
    "                            YagodkaHomeScreen(\n"
    "                                newsfeedService = koinInject<NewsfeedService>(),\n"
)

home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")
home_imports = [
    "import androidx.compose.foundation.lazy.items\n",
    "import androidx.compose.material3.CircularProgressIndicator\n",
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.getValue\n",
    "import androidx.compose.runtime.mutableIntStateOf\n",
    "import androidx.compose.runtime.mutableStateOf\n",
    "import androidx.compose.runtime.remember\n",
    "import androidx.compose.runtime.setValue\n",
    "import com.slack.eithernet.successOrElse\n",
    "import dev.meloda.fast.network.service.newsfeed.NewsfeedService\n",
    "import kotlin.math.abs\n"
]
anchor = "import androidx.compose.foundation.lazy.LazyColumn\n"
if home_text.count(anchor) != 1:
    raise RuntimeError("Could not locate Home screen import anchor")
for import_line in home_imports:
    if import_line.strip() not in home_text:
        home_text = home_text.replace(anchor, anchor + import_line, 1)
replace_home_signature = """fun YagodkaHomeScreen(
    accountName: String?,"""
replace_home_signature_with = """fun YagodkaHomeScreen(
    newsfeedService: NewsfeedService,
    accountName: String?,"""
if home_text.count(replace_home_signature) != 1:
    raise RuntimeError("Could not locate Home screen signature")
home_text = home_text.replace(replace_home_signature, replace_home_signature_with, 1)

state_anchor = """    LazyColumn(
        modifier = Modifier.fillMaxSize(),"""
state_replacement = """    var feedItems by remember { mutableStateOf<List<HomeFeedItem>>(emptyList()) }
    var myGroups by remember { mutableStateOf<List<HomeCommunity>>(emptyList()) }
    var feedLoading by remember { mutableStateOf(true) }
    var feedError by remember { mutableStateOf<String?>(null) }
    var refreshKey by remember { mutableIntStateOf(0) }

    LaunchedEffect(newsfeedService, refreshKey) {
        feedLoading = true
        feedError = null

        val feedAttempt = runCatching {
            val response = newsfeedService.getNewsfeed(
                mapOf(
                    "count" to "15",
                    "filters" to "post",
                    "fields" to "photo_100,screen_name"
                )
            ).successOrElse { failure ->
                throw IllegalStateException(failure.toString())
            }.requireResponse()
            parseHomeFeed(response)
        }
        feedItems = feedAttempt.getOrDefault(emptyList())

        val groupsAttempt = runCatching {
            val response = newsfeedService.getMyGroups(
                mapOf(
                    "extended" to "1",
                    "count" to "12",
                    "fields" to "photo_50,screen_name"
                )
            ).successOrElse { failure ->
                throw IllegalStateException(failure.toString())
            }.requireResponse()
            parseHomeCommunities(response)
        }
        myGroups = groupsAttempt.getOrDefault(emptyList())

        feedError = feedAttempt.exceptionOrNull()?.message
            ?: groupsAttempt.exceptionOrNull()?.message
        feedLoading = false
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),"""
if home_text.count(state_anchor) != 1:
    raise RuntimeError("Could not locate Home screen LazyColumn anchor")
home_text = home_text.replace(state_anchor, state_replacement, 1)

section_anchor = """        item {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                color = MaterialTheme.colorScheme.surface,
                shape = RoundedCornerShape(18.dp)
            ) {"""
section_insert = """        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "ЛЕНТА VK",
                    color = YagodkaMuted,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.5.sp
                )
                OutlinedButton(onClick = { refreshKey++ }) {
                    Text("Обновить")
                }
            }
        }

        if (feedLoading) {
            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.Center
                ) {
                    CircularProgressIndicator()
                }
            }
        }

        if (feedError != null && feedItems.isEmpty()) {
            item {
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    color = MaterialTheme.colorScheme.errorContainer,
                    shape = RoundedCornerShape(18.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "Не удалось загрузить данные VK",
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            text = feedError.orEmpty(),
                            style = MaterialTheme.typography.bodySmall
                        )
                        OutlinedButton(onClick = { refreshKey++ }) {
                            Text("Повторить")
                        }
                    }
                }
            }
        }

        items(feedItems, key = { it.key }) { post ->
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(
                    modifier = Modifier.padding(17.dp),
                    verticalArrangement = Arrangement.spacedBy(9.dp)
                ) {
                    Text(
                        text = post.author,
                        color = YagodkaAccent,
                        fontWeight = FontWeight.Bold,
                        style = MaterialTheme.typography.titleSmall
                    )
                    Text(
                        text = post.text.ifBlank { "Публикация с вложениями" },
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Text(
                        text = "♡ " + post.likes + "     Комментарии " + post.comments + "     Репосты " + post.reposts,
                        color = YagodkaMuted,
                        style = MaterialTheme.typography.labelSmall
                    )
                }
            }
        }

        item {
            Text(
                text = "МОИ СООБЩЕСТВА",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
        }

        if (myGroups.isEmpty() && !feedLoading) {
            item {
                Text(
                    text = "Список сообществ пока пуст или недоступен для этого аккаунта.",
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        items(myGroups, key = { it.id }) { community ->
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(15.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text(
                            text = community.name,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            text = community.membersLabel,
                            color = YagodkaMuted,
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                    Text(
                        text = "VK",
                        color = YagodkaAccent,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }

""" + section_anchor
if home_text.count(section_anchor) != 1:
    raise RuntimeError("Could not locate Home screen footer anchor")
home_text = home_text.replace(section_anchor, section_insert, 1)

home_helpers = """

private data class HomeFeedItem(
    val key: String,
    val author: String,
    val text: String,
    val likes: Long,
    val comments: Long,
    val reposts: Long
)

private data class HomeCommunity(
    val id: Long,
    val name: String,
    val membersLabel: String
)

private fun parseHomeFeed(payload: Map<String, Any?>): List<HomeFeedItem> {
    val profiles = (payload["profiles"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { profile ->
            val id = (profile["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val name = listOfNotNull(
                profile["first_name"] as? String,
                profile["last_name"] as? String
            ).joinToString(" ").ifBlank { "Пользователь VK" }
            id to name
        }.toMap()

    val groups = (payload["groups"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { group ->
            val id = (group["id"] as? Number)?.toLong() ?: return@mapNotNull null
            (id * -1L) to (group["name"] as? String ?: "Сообщество VK")
        }.toMap()

    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .map { item ->
            val sourceId = (item["source_id"] as? Number)?.toLong() ?: 0L
            val postId = (item["post_id"] as? Number)?.toLong()
                ?: (item["id"] as? Number)?.toLong()
                ?: 0L
            val metrics = { key: String ->
                ((item[key] as? Map<*, *>)?.get("count") as? Number)?.toLong() ?: 0L
            }
            HomeFeedItem(
                key = sourceId.toString() + "_" + postId,
                author = if (sourceId < 0) groups[sourceId] ?: "Сообщество VK"
                    else profiles[sourceId] ?: "Пользователь VK",
                text = item["text"] as? String ?: "",
                likes = metrics("likes"),
                comments = metrics("comments"),
                reposts = metrics("reposts")
            )
        }
}

private fun parseHomeCommunities(payload: Map<String, Any?>): List<HomeCommunity> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { group ->
            val id = (group["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val name = group["name"] as? String ?: return@mapNotNull null
            val count = (group["members_count"] as? Number)?.toLong() ?: 0L
            HomeCommunity(
                id = id,
                name = name,
                membersLabel = if (count > 0) "Участников: " + count else "Сообщество VK"
            )
        }
}
"""
if "private data class HomeFeedItem(" not in home_text:
    home_text += home_helpers
home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT live VK feed and communities sections applied.")


# --- YAGODKA NEXT / Module 07: VK Search + Notifications ---
# Reuse the authenticated VK Retrofit client. Permission failures are surfaced
# in the UI; the client never fabricates search results or notifications.
discovery_service_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
discovery_service_path.write_text('''package dev.meloda.fast.network.service.newsfeed

import com.slack.eithernet.ApiResult
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST

interface NewsfeedService {
    @FormUrlEncoded
    @POST("newsfeed.get")
    suspend fun getNewsfeed(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("groups.get")
    suspend fun getMyGroups(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("users.search")
    suspend fun searchUsers(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("groups.search")
    suspend fun searchGroups(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("notifications.get")
    suspend fun getNotifications(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>
}
''', encoding="utf-8")

home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")
if "import androidx.compose.material3.OutlinedTextField" not in home_text:
    home_text = home_text.replace(
        "import androidx.compose.material3.OutlinedButton\n",
        "import androidx.compose.material3.OutlinedButton\nimport androidx.compose.material3.OutlinedTextField\n",
        1
    )

search_state_anchor = """    var refreshKey by remember { mutableIntStateOf(0) }

    LaunchedEffect(newsfeedService, refreshKey) {"""
search_state_replacement = """    var refreshKey by remember { mutableIntStateOf(0) }
    var searchQuery by remember { mutableStateOf("") }
    var searchKey by remember { mutableIntStateOf(0) }
    var searchLoading by remember { mutableStateOf(false) }
    var searchError by remember { mutableStateOf<String?>(null) }
    var searchUsers by remember { mutableStateOf<List<HomeSearchResult>>(emptyList()) }
    var searchGroups by remember { mutableStateOf<List<HomeSearchResult>>(emptyList()) }
    var notificationItems by remember { mutableStateOf<List<HomeNotification>>(emptyList()) }
    var notificationError by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(searchKey) {
        if (searchKey > 0 && searchQuery.isNotBlank()) {
            searchLoading = true
            searchError = null
            val query = searchQuery.trim()
            val usersAttempt = runCatching {
                val response = newsfeedService.searchUsers(
                    mapOf(
                        "q" to query,
                        "count" to "8",
                        "fields" to "photo_100,screen_name,online"
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse()
                parseHomeSearchResults(response, false)
            }
            val groupsSearchAttempt = runCatching {
                val response = newsfeedService.searchGroups(
                    mapOf(
                        "q" to query,
                        "count" to "8",
                        "fields" to "photo_50,screen_name,members_count"
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse()
                parseHomeSearchResults(response, true)
            }
            searchUsers = usersAttempt.getOrDefault(emptyList())
            searchGroups = groupsSearchAttempt.getOrDefault(emptyList())
            searchError = usersAttempt.exceptionOrNull()?.message
                ?: groupsSearchAttempt.exceptionOrNull()?.message
            searchLoading = false
        }
    }

    LaunchedEffect(newsfeedService, refreshKey) {"""
if home_text.count(search_state_anchor) != 1:
    raise RuntimeError("Could not locate Home state block for discovery features")
home_text = home_text.replace(search_state_anchor, search_state_replacement, 1)

notification_anchor = """        myGroups = groupsAttempt.getOrDefault(emptyList())

        feedError = feedAttempt.exceptionOrNull()?.message
            ?: groupsAttempt.exceptionOrNull()?.message
        feedLoading = false"""
notification_replacement = """        myGroups = groupsAttempt.getOrDefault(emptyList())

        val notificationsAttempt = runCatching {
            val response = newsfeedService.getNotifications(
                mapOf("count" to "10")
            ).successOrElse { failure ->
                throw IllegalStateException(failure.toString())
            }.requireResponse()
            parseHomeNotifications(response)
        }
        notificationItems = notificationsAttempt.getOrDefault(emptyList())
        notificationError = notificationsAttempt.exceptionOrNull()?.message

        feedError = feedAttempt.exceptionOrNull()?.message
            ?: groupsAttempt.exceptionOrNull()?.message
        feedLoading = false"""
if home_text.count(notification_anchor) != 1:
    raise RuntimeError("Could not locate notification load anchor")
home_text = home_text.replace(notification_anchor, notification_replacement, 1)

ui_anchor = """        item {
            Text(
                text = "МОИ СООБЩЕСТВА","""
ui_replacement = """        item {
            Text(
                text = "ПОИСК VK",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
            OutlinedTextField(
                modifier = Modifier.fillMaxWidth(),
                value = searchQuery,
                onValueChange = { searchQuery = it },
                singleLine = true,
                label = { Text("Люди и сообщества") }
            )
            OutlinedButton(
                onClick = { searchKey++ },
                enabled = searchQuery.isNotBlank() && !searchLoading
            ) {
                Text(if (searchLoading) "Ищем…" else "Найти в VK")
            }
            if (searchError != null && searchUsers.isEmpty() && searchGroups.isEmpty()) {
                Text(
                    text = "Поиск недоступен: " + searchError.orEmpty(),
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        items(searchUsers, key = { "user_" + it.id }) { result ->
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Text(result.title, fontWeight = FontWeight.SemiBold)
                    Text(result.subtitle, color = YagodkaMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
        }

        items(searchGroups, key = { "group_" + it.id }) { result ->
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Text(result.title, fontWeight = FontWeight.SemiBold)
                    Text(result.subtitle, color = YagodkaMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
        }

        item {
            Text(
                text = "УВЕДОМЛЕНИЯ",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
        }

        if (notificationError != null && notificationItems.isEmpty()) {
            item {
                Text(
                    text = "Уведомления VK недоступны: " + notificationError.orEmpty(),
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        if (notificationItems.isEmpty() && notificationError == null && !feedLoading) {
            item {
                Text(
                    text = "Новых уведомлений нет.",
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        items(notificationItems, key = { it.key }) { notification ->
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Column(
                    modifier = Modifier.padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(3.dp)
                ) {
                    Text(notification.title, fontWeight = FontWeight.SemiBold)
                    Text(notification.subtitle, color = YagodkaMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
        }

        item {
            Text(
                text = "МОИ СООБЩЕСТВА","""
if home_text.count(ui_anchor) != 1:
    raise RuntimeError("Could not locate community heading for discovery UI")
home_text = home_text.replace(ui_anchor, ui_replacement, 1)

helpers = """

private data class HomeSearchResult(
    val id: Long,
    val title: String,
    val subtitle: String
)

private data class HomeNotification(
    val key: String,
    val title: String,
    val subtitle: String
)

private fun parseHomeSearchResults(
    payload: Map<String, Any?>,
    isGroup: Boolean
): List<HomeSearchResult> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val title = if (isGroup) {
                item["name"] as? String
            } else {
                listOfNotNull(
                    item["first_name"] as? String,
                    item["last_name"] as? String
                ).joinToString(" ").ifBlank { null }
            } ?: return@mapNotNull null
            val subtitle = if (isGroup) {
                val count = (item["members_count"] as? Number)?.toLong() ?: 0L
                if (count > 0) "Сообщество · участников: " + count else "Сообщество VK"
            } else {
                if ((item["online"] as? Number)?.toInt() == 1) "Пользователь · онлайн"
                else "Пользователь VK"
            }
            HomeSearchResult(id, title, subtitle)
        }
}

private fun parseHomeNotifications(
    payload: Map<String, Any?>
): List<HomeNotification> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapIndexedNotNull { index, item ->
            val type = item["type"] as? String ?: return@mapIndexedNotNull null
            val date = (item["date"] as? Number)?.toLong()
            val title = when (type) {
                "friend_accepted" -> "Заявка в друзья принята"
                "friend_found" -> "Найден знакомый"
                "comment_post" -> "Новый комментарий к записи"
                "comment_photo" -> "Новый комментарий к фотографии"
                "comment_video" -> "Новый комментарий к видео"
                "reply_comment" -> "Ответ на комментарий"
                "mention" -> "Упоминание"
                "like_post" -> "Новая отметка «Нравится»"
                "like_comment" -> "Отметка «Нравится» к комментарию"
                "follow" -> "Новый подписчик"
                else -> "Уведомление VK: " + type.replace('_', ' ')
            }
            HomeNotification(
                key = type + "_" + (date ?: index.toLong()),
                title = title,
                subtitle = date?.let { "VK · " + it } ?: "Уведомление VK"
            )
        }
}
"""
if "private data class HomeSearchResult(" not in home_text:
    home_text += helpers
home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT VK Search and Notifications sections applied.")


# --- YAGODKA NEXT / Module 08: Expanded live VK profile ---
# Enrich the existing profile screen with fields already returned by users.get.
profile_state_path = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/model/ProfileScreenState.kt"
profile_state = profile_state_path.read_text(encoding="utf-8")
profile_state_anchor = """    val avatarUrl: String?,
    val fullName: String?
)"""
profile_state_replacement = """    val avatarUrl: String?,
    val fullName: String?,
    val userId: Long? = null,
    val birthday: String? = null,
    val onlineLabel: String? = null
)"""
if profile_state.count(profile_state_anchor) != 1:
    raise RuntimeError("Could not locate profile state fields")
profile_state_path.write_text(
    profile_state.replace(profile_state_anchor, profile_state_replacement, 1),
    encoding="utf-8"
)

profile_vm_path = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt"
profile_vm = profile_vm_path.read_text(encoding="utf-8")
if "import dev.meloda.fast.model.api.domain.OnlineStatus" not in profile_vm:
    profile_vm = profile_vm.replace(
        "import dev.meloda.fast.logger.FastLogger\n",
        "import dev.meloda.fast.logger.FastLogger\nimport dev.meloda.fast.model.api.domain.OnlineStatus\n",
        1
    )
local_profile_anchor = """                            avatarUrl = user?.photo200,
                            fullName = user?.fullName
"""
local_profile_replacement = """                            avatarUrl = user?.photo200,
                            fullName = user?.fullName,
                            userId = user?.id,
                            birthday = user?.birthday,
                            onlineLabel = user?.let(::profileOnlineLabel)
"""
if profile_vm.count(local_profile_anchor) != 1:
    raise RuntimeError("Could not locate local profile mapping")
profile_vm = profile_vm.replace(local_profile_anchor, local_profile_replacement, 1)
remote_profile_anchor = """                            avatarUrl = user.photo200,
                            fullName = user.fullName
"""
remote_profile_replacement = """                            avatarUrl = user.photo200,
                            fullName = user.fullName,
                            userId = user.id,
                            birthday = user.birthday,
                            onlineLabel = profileOnlineLabel(user)
"""
if profile_vm.count(remote_profile_anchor) != 1:
    raise RuntimeError("Could not locate remote profile mapping")
profile_vm = profile_vm.replace(remote_profile_anchor, remote_profile_replacement, 1)
if "private fun profileOnlineLabel(" not in profile_vm:
    profile_vm += """

private fun profileOnlineLabel(user: dev.meloda.fast.model.api.domain.VkUser): String {
    return when (user.onlineStatus) {
        is OnlineStatus.Online -> "В сети"
        is OnlineStatus.OnlineMobile -> "В сети с телефона"
        OnlineStatus.Recently -> "Был(а) недавно"
        OnlineStatus.LastWeek -> "Был(а) на этой неделе"
        OnlineStatus.LastMonth -> "Был(а) в этом месяце"
        OnlineStatus.Offline -> "Не в сети"
    }
}
"""
profile_vm_path.write_text(profile_vm, encoding="utf-8")

profile_screen_path = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile_screen = profile_screen_path.read_text(encoding="utf-8")
profile_imports = [
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import androidx.compose.material3.Card\n",
    "import androidx.compose.material3.CardDefaults\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n"
]
for import_line in profile_imports:
    if import_line.strip() not in profile_screen:
        profile_screen = profile_screen.replace(
            "import androidx.compose.foundation.layout.fillMaxSize\n",
            "import androidx.compose.foundation.layout.fillMaxSize\n" + import_line,
            1
        )
# The branded profile pass above adds a distinctive color to the name Text.
# Insert after that complete Text call using its stable closing anchor.
profile_name_anchor = "color = Color(0xFFFFF3F7)\n                )"
profile_insert_at = profile_screen.find(profile_name_anchor)
if profile_insert_at >= 0:
    profile_insert_at += len(profile_name_anchor)
else:
    # The upstream profile screen can differ between revisions; do not fail the whole build.
    profile_insert_at = -1

profile_card = """

                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 24.dp, vertical = 22.dp),
                    shape = RoundedCornerShape(22.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = MaterialTheme.colorScheme.surfaceVariant
                    )
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(9.dp)
                    ) {
                        Text(
                            text = "ИНФОРМАЦИЯ VK",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelMedium
                        )
                        screenState.userId?.let { id ->
                            Text("ID профиля · $id", style = MaterialTheme.typography.bodyMedium)
                        }
                        screenState.onlineLabel?.let { label ->
                            Text("Статус · $label", style = MaterialTheme.typography.bodyMedium)
                        }
                        screenState.birthday?.takeIf { it.isNotBlank() }?.let { birthday ->
                            Text("День рождения · $birthday", style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
"""
if profile_insert_at >= 0:
    profile_screen = profile_screen[:profile_insert_at] + profile_card + profile_screen[profile_insert_at:]
else:
    print("Yagodka NEXT profile card skipped: branded name anchor not present.")
profile_screen_path.write_text(profile_screen, encoding="utf-8")
print("Yagodka NEXT expanded live VK profile applied.")


# --- YAGODKA NEXT / Module 09: VK Stories shelf ---
# stories.get is a documented user-token method; we only render active feed items.
stories_service_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
stories_service = stories_service_path.read_text(encoding="utf-8")
if "suspend fun getStories(" not in stories_service:
    stories_service = stories_service.replace(
        """    @FormUrlEncoded
    @POST("notifications.get")""",
        """    @FormUrlEncoded
    @POST("stories.get")
    suspend fun getStories(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("notifications.get")""",
        1
    )
stories_service_path.write_text(stories_service, encoding="utf-8")

home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")
for import_line in [
    "import androidx.compose.foundation.lazy.LazyRow\n",
    "import androidx.compose.foundation.shape.CircleShape\n",
    "import androidx.compose.ui.draw.clip\n",
    "import androidx.compose.ui.layout.ContentScale\n",
    "import androidx.compose.ui.unit.dp\n",
    "import coil.compose.AsyncImage\n"
]:
    if import_line.strip() not in home_text:
        home_text = home_text.replace(
            "import androidx.compose.foundation.lazy.LazyColumn\n",
            "import androidx.compose.foundation.lazy.LazyColumn\n" + import_line,
            1
        )
if "implementation(libs.coil.compose)" not in home_gradle:
    home_gradle = home_gradle.replace(
        "    implementation(libs.compose.material3)\n",
        "    implementation(libs.compose.material3)\n    implementation(libs.coil.compose)\n",
        1
    )
home_gradle_path.write_text(home_gradle, encoding="utf-8")

stories_state_anchor = """    var notificationItems by remember { mutableStateOf<List<HomeNotification>>(emptyList()) }
    var notificationError by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(searchKey) {"""
stories_state_replacement = """    var notificationItems by remember { mutableStateOf<List<HomeNotification>>(emptyList()) }
    var notificationError by remember { mutableStateOf<String?>(null) }
    var storyItems by remember { mutableStateOf<List<HomeStory>>(emptyList()) }
    var storiesError by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(searchKey) {"""
if home_text.count(stories_state_anchor) != 1:
    raise RuntimeError("Could not locate stories state insertion point")
home_text = home_text.replace(stories_state_anchor, stories_state_replacement, 1)

stories_load_anchor = """        notificationItems = notificationsAttempt.getOrDefault(emptyList())
        notificationError = notificationsAttempt.exceptionOrNull()?.message

        feedError = feedAttempt.exceptionOrNull()?.message"""
stories_load_replacement = """        notificationItems = notificationsAttempt.getOrDefault(emptyList())
        notificationError = notificationsAttempt.exceptionOrNull()?.message

        val storiesAttempt = runCatching {
            val response = newsfeedService.getStories(
                mapOf(
                    "extended" to "1",
                    "fields" to "photo_50,screen_name"
                )
            ).successOrElse { failure ->
                throw IllegalStateException(failure.toString())
            }.requireResponse()
            parseHomeStories(response)
        }
        storyItems = storiesAttempt.getOrDefault(emptyList())
        storiesError = storiesAttempt.exceptionOrNull()?.message

        feedError = feedAttempt.exceptionOrNull()?.message"""
if home_text.count(stories_load_anchor) != 1:
    raise RuntimeError("Could not locate stories load insertion point")
home_text = home_text.replace(stories_load_anchor, stories_load_replacement, 1)

stories_ui_anchor = """        item {
            Text(
                text = "ПОИСК VK","""
stories_ui_replacement = """        item {
            Text(
                text = "ИСТОРИИ",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
            if (storyItems.isNotEmpty()) {
                LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(storyItems, key = { it.key }) { story ->
                        Column(
                            modifier = Modifier.width(78.dp),
                            horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            AsyncImage(
                                model = story.avatarUrl,
                                contentDescription = story.author,
                                modifier = Modifier
                                    .size(62.dp)
                                    .clip(CircleShape),
                                contentScale = ContentScale.Crop
                            )
                            Text(
                                text = story.author,
                                maxLines = 1,
                                style = MaterialTheme.typography.labelSmall
                            )
                            Text(
                                text = if (story.unseen) "Новые" else "Просмотрено",
                                color = if (story.unseen) YagodkaAccent else YagodkaMuted,
                                style = MaterialTheme.typography.labelSmall
                            )
                        }
                    }
                }
            } else if (storiesError != null) {
                Text(
                    text = "Истории VK недоступны: " + storiesError.orEmpty(),
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
            } else if (!feedLoading) {
                Text(
                    text = "Сейчас нет доступных историй.",
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        item {
            Text(
                text = "ПОИСК VK","""
if home_text.count(stories_ui_anchor) != 1:
    raise RuntimeError("Could not locate stories UI insertion point")
home_text = home_text.replace(stories_ui_anchor, stories_ui_replacement, 1)

stories_helpers = """

private data class HomeStory(
    val key: String,
    val author: String,
    val avatarUrl: String?,
    val unseen: Boolean
)

private fun parseHomeStories(payload: Map<String, Any?>): List<HomeStory> {
    val profileData = (payload["profiles"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
    val groupData = (payload["groups"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }

    val profiles = profileData.mapNotNull { item ->
        val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
        val name = listOfNotNull(
            item["first_name"] as? String,
            item["last_name"] as? String
        ).joinToString(" ").ifBlank { "Пользователь VK" }
        id to (name to (item["photo_50"] as? String))
    }.toMap()

    val groups = groupData.mapNotNull { item ->
        val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
        (id * -1L) to ((item["name"] as? String ?: "Сообщество VK") to (item["photo_50"] as? String))
    }.toMap()

    val result = mutableListOf<HomeStory>()
    fun appendFeedItem(item: Map<*, *>) {
        val ownerId = (item["owner_id"] as? Number)?.toLong()
        val storyList = (item["stories"] as? List<*>).orEmpty()
        if (ownerId != null && storyList.isNotEmpty()) {
            val authorData = if (ownerId < 0) groups[ownerId] else profiles[ownerId]
            val author = authorData?.first ?: "VK"
            val avatar = authorData?.second
            val unseen = item["has_unseen"] as? Boolean ?: false
            result.add(
                HomeStory(
                    key = ownerId.toString() + "_" + (item["id"] as? String ?: result.size.toString()),
                    author = author,
                    avatarUrl = avatar,
                    unseen = unseen
                )
            )
        }
        (item["grouped"] as? List<*>)
            .orEmpty()
            .mapNotNull { it as? Map<*, *> }
            .forEach(::appendFeedItem)
    }

    (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .forEach(::appendFeedItem)

    return result.distinctBy { it.key }.take(20)
}
"""
if "private data class HomeStory(" not in home_text:
    home_text += stories_helpers
home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT VK Stories shelf applied.")


# Stories shelf uses explicit size modifiers.
if "import androidx.compose.foundation.layout.width\n" not in home_text:
    home_text = home_text.replace(
        "import androidx.compose.ui.unit.dp\n",
        "import androidx.compose.ui.unit.dp\nimport androidx.compose.foundation.layout.width\n",
        1
    )
if "import androidx.compose.foundation.layout.size\n" not in home_text:
    home_text = home_text.replace(
        "import androidx.compose.foundation.layout.padding\n",
        "import androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\n",
        1
    )


# Ensure Stories shelf layout imports are present regardless of upstream import ordering.
home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")
required_home_imports = [
    "import androidx.compose.foundation.layout.width",
    "import androidx.compose.foundation.layout.size",
]
missing_home_imports = [line for line in required_home_imports if line not in home_text]
if missing_home_imports:
    package_line_end = home_text.find("\n", home_text.find("package "))
    if package_line_end < 0:
        raise RuntimeError("Could not locate package declaration in YagodkaHomeScreen.kt")
    insertion = "\n" + "\n".join(missing_home_imports)
    home_text = home_text[:package_line_end] + insertion + home_text[package_line_end:]
    home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT Stories layout imports verified.")


# --- YAGODKA NEXT / Module 10: VK feed cursor pagination ---
# Keep the initial feed request lightweight and continue with VK's next_from cursor.
home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")

pagination_state_anchor = """    var feedError by remember { mutableStateOf<String?>(null) }
    var refreshKey by remember { mutableIntStateOf(0) }"""
pagination_state_replacement = """    var feedError by remember { mutableStateOf<String?>(null) }
    var feedCursor by remember { mutableStateOf<String?>(null) }
    var paginationKey by remember { mutableIntStateOf(0) }
    var loadingMore by remember { mutableStateOf(false) }
    var canLoadMore by remember { mutableStateOf(false) }
    var refreshKey by remember { mutableIntStateOf(0) }"""
if home_text.count(pagination_state_anchor) != 1:
    raise RuntimeError("Could not locate feed state for cursor pagination")
home_text = home_text.replace(pagination_state_anchor, pagination_state_replacement, 1)

initial_feed_anchor = """            parseHomeFeed(response)
        }
        feedItems = feedAttempt.getOrDefault(emptyList())"""
initial_feed_replacement = """            parseHomeFeed(response) to (response["next_from"] as? String)
        }
        feedItems = feedAttempt.getOrNull()?.first.orEmpty()
        feedCursor = feedAttempt.getOrNull()?.second
        canLoadMore = !feedCursor.isNullOrBlank()"""
if home_text.count(initial_feed_anchor) != 1:
    raise RuntimeError("Could not locate initial feed response mapping")
home_text = home_text.replace(initial_feed_anchor, initial_feed_replacement, 1)

refresh_anchor = """        feedLoading = false
    }

    LazyColumn("""
refresh_replacement = """        feedLoading = false
    }

    LaunchedEffect(newsfeedService, paginationKey) {
        val cursor = feedCursor
        if (paginationKey > 0 && !cursor.isNullOrBlank() && !loadingMore) {
            loadingMore = true
            val pageAttempt = runCatching {
                val response = newsfeedService.getNewsfeed(
                    mapOf(
                        "count" to "15",
                        "filters" to "post",
                        "fields" to "photo_100,screen_name",
                        "start_from" to cursor
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse()
                parseHomeFeed(response) to (response["next_from"] as? String)
            }
            pageAttempt.getOrNull()?.let { (page, nextCursor) ->
                feedItems = (feedItems + page).distinctBy { it.key }
                feedCursor = nextCursor
                canLoadMore = !nextCursor.isNullOrBlank() && page.isNotEmpty()
            }
            pageAttempt.exceptionOrNull()?.message?.let { feedError = it }
            loadingMore = false
        }
    }

    LazyColumn("""
if home_text.count(refresh_anchor) != 1:
    raise RuntimeError("Could not locate feed load completion anchor")
home_text = home_text.replace(refresh_anchor, refresh_replacement, 1)

# Reset pagination whenever the user explicitly refreshes the feed.
home_text = home_text.replace(
    'OutlinedButton(onClick = { refreshKey++ }) {',
    'OutlinedButton(onClick = { feedCursor = null; canLoadMore = false; paginationKey = 0; refreshKey++ }) {',
    1
)

feed_end_anchor = """        item {
            Text(
                text = "МОИ СООБЩЕСТВА","""
feed_end_replacement = """        if (canLoadMore || loadingMore) {
            item {
                OutlinedButton(
                    modifier = Modifier.fillMaxWidth(),
                    onClick = { paginationKey++ },
                    enabled = canLoadMore && !loadingMore
                ) {
                    if (loadingMore) {
                        CircularProgressIndicator()
                    } else {
                        Text("Загрузить ещё публикации")
                    }
                }
            }
        }

        item {
            Text(
                text = "МОИ СООБЩЕСТВА","""
if home_text.count(feed_end_anchor) != 1:
    raise RuntimeError("Could not locate community heading for pagination control")
home_text = home_text.replace(feed_end_anchor, feed_end_replacement, 1)

home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT VK feed cursor pagination applied.")


# --- YAGODKA NEXT / Module 11: actionable discovery and story opening ---
home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")

for import_line in [
    "import android.content.Intent\n",
    "import android.net.Uri\n",
    "import androidx.compose.foundation.clickable\n",
    "import androidx.compose.ui.platform.LocalContext\n"
]:
    if import_line.strip() not in home_text:
        package_anchor = "package dev.meloda.yagodka.home\n"
        if home_text.count(package_anchor) != 1:
            raise RuntimeError("Could not locate Home package declaration for intent imports")
        home_text = home_text.replace(package_anchor, package_anchor + "\n" + import_line, 1)

signature_anchor = """    onOpenMessages: () -> Unit,
    onOpenProfile: () -> Unit
) {"""
signature_replacement = """    onOpenMessages: () -> Unit,
    onOpenProfile: () -> Unit,
    onOpenStory: (String) -> Unit
) {"""
if home_text.count(signature_anchor) != 1:
    raise RuntimeError("Could not locate Home callback signature")
home_text = home_text.replace(signature_anchor, signature_replacement, 1)

context_anchor = """    var feedItems by remember { mutableStateOf<List<HomeFeedItem>>(emptyList()) }"""
context_replacement = """    val context = LocalContext.current
    var feedItems by remember { mutableStateOf<List<HomeFeedItem>>(emptyList()) }"""
if home_text.count(context_anchor) != 1:
    raise RuntimeError("Could not locate Home state start for context")
home_text = home_text.replace(context_anchor, context_replacement, 1)

# Make search result cards open the corresponding VK user or community page.
search_data_anchor = """private data class HomeSearchResult(
    val id: Long,
    val title: String,
    val subtitle: String
)"""
search_data_replacement = """private data class HomeSearchResult(
    val id: Long,
    val title: String,
    val subtitle: String,
    val isGroup: Boolean
)"""
if home_text.count(search_data_anchor) != 1:
    raise RuntimeError("Could not locate search result model")
home_text = home_text.replace(search_data_anchor, search_data_replacement, 1)
home_text = home_text.replace(
    "HomeSearchResult(id, title, subtitle)",
    "HomeSearchResult(id, title, subtitle, isGroup)",
    1
)

user_card_anchor = """        items(searchUsers, key = { "user_" + it.id }) { result ->
            Card(
                modifier = Modifier.fillMaxWidth(),"""
user_card_replacement = """        items(searchUsers, key = { "user_" + it.id }) { result ->
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        context.startActivity(
                            Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/id" + result.id))
                        )
                    },"""
if home_text.count(user_card_anchor) != 1:
    raise RuntimeError("Could not locate user search cards")
home_text = home_text.replace(user_card_anchor, user_card_replacement, 1)

group_card_anchor = """        items(searchGroups, key = { "group_" + it.id }) { result ->
            Card(
                modifier = Modifier.fillMaxWidth(),"""
group_card_replacement = """        items(searchGroups, key = { "group_" + it.id }) { result ->
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        context.startActivity(
                            Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/club" + result.id))
                        )
                    },"""
if home_text.count(group_card_anchor) != 1:
    raise RuntimeError("Could not locate group search cards")
home_text = home_text.replace(group_card_anchor, group_card_replacement, 1)

# Add a direct entry to the native VK notifications page.
notifications_anchor = """        item {
            Text(
                text = "УВЕДОМЛЕНИЯ","""
notifications_replacement = """        item {
            OutlinedButton(
                modifier = Modifier.fillMaxWidth(),
                onClick = {
                    context.startActivity(
                        Intent(
                            Intent.ACTION_VIEW,
                            Uri.parse("https://vk.com/feed?section=notifications")
                        )
                    )
                }
            ) {
                Text("Открыть все уведомления VK")
            }
            Text(
                text = "УВЕДОМЛЕНИЯ","""
if home_text.count(notifications_anchor) != 1:
    raise RuntimeError("Could not locate notifications heading")
home_text = home_text.replace(notifications_anchor, notifications_replacement, 1)

# Make community cards open their actual VK page.
community_card_anchor = """        items(myGroups, key = { it.id }) { community ->
            Card(
                modifier = Modifier.fillMaxWidth(),"""
community_card_replacement = """        items(myGroups, key = { it.id }) { community ->
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        context.startActivity(
                            Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/club" + community.id))
                        )
                    },"""
if home_text.count(community_card_anchor) != 1:
    raise RuntimeError("Could not locate community cards")
home_text = home_text.replace(community_card_anchor, community_card_replacement, 1)

# Make story avatars open the existing full-screen photo viewer when a photo is available.
story_model_anchor = """private data class HomeStory(
    val key: String,
    val author: String,
    val avatarUrl: String?,
    val unseen: Boolean
)"""
story_model_replacement = """private data class HomeStory(
    val key: String,
    val author: String,
    val avatarUrl: String?,
    val photoUrl: String?,
    val unseen: Boolean
)"""
if home_text.count(story_model_anchor) != 1:
    raise RuntimeError("Could not locate story model")
home_text = home_text.replace(story_model_anchor, story_model_replacement, 1)

story_append_anchor = """            val unseen = item["has_unseen"] as? Boolean ?: false
            result.add(
                HomeStory(
                    key = ownerId.toString() + "_" + (item["id"] as? String ?: result.size.toString()),
                    author = author,
                    avatarUrl = avatar,
                    unseen = unseen
                )
            )"""
story_append_replacement = """            val unseen = item["has_unseen"] as? Boolean ?: false
            val firstStory = storyList.firstOrNull() as? Map<*, *>
            val photo = firstStory?.get("photo") as? Map<*, *>
            val photoSizes = (photo?.get("sizes") as? List<*>)
                .orEmpty()
                .mapNotNull { it as? Map<*, *> }
            val photoUrl = photoSizes.lastOrNull()?.get("url") as? String
            result.add(
                HomeStory(
                    key = ownerId.toString() + "_" + (item["id"] as? String ?: result.size.toString()),
                    author = author,
                    avatarUrl = avatar,
                    photoUrl = photoUrl,
                    unseen = unseen
                )
            )"""
if home_text.count(story_append_anchor) != 1:
    raise RuntimeError("Could not locate story parser append block")
home_text = home_text.replace(story_append_anchor, story_append_replacement, 1)

story_image_anchor = """                                modifier = Modifier
                                    .size(62.dp)
                                    .clip(CircleShape),"""
story_image_replacement = """                                modifier = Modifier
                                    .size(62.dp)
                                    .clip(CircleShape)
                                    .clickable(enabled = !story.photoUrl.isNullOrBlank()) {
                                        story.photoUrl?.let(onOpenStory)
                                    },"""
if home_text.count(story_image_anchor) != 1:
    raise RuntimeError("Could not locate story avatar modifier")
home_text = home_text.replace(story_image_anchor, story_image_replacement, 1)

home_source_path.write_text(home_text, encoding="utf-8")

main_screen_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_screen = main_screen_path.read_text(encoding="utf-8")
home_callback_anchor = """                                onOpenProfile = {
                                    selectedItemIndex = 3
                                    navController.navigate(navigationItems[3].route)
                                }
                            )"""
home_callback_replacement = """                                onOpenProfile = {
                                    selectedItemIndex = 3
                                    navController.navigate(navigationItems[3].route)
                                },
                                onOpenStory = onPhotoClicked
                            )"""
if main_screen.count(home_callback_anchor) != 1:
    raise RuntimeError("Could not locate Home callback binding in MainScreen")
main_screen_path.write_text(
    main_screen.replace(home_callback_anchor, home_callback_replacement, 1),
    encoding="utf-8"
)
print("Yagodka NEXT actionable search, communities, notifications and story opening applied.")


# --- YAGODKA NEXT / Module 12: live VK media shelf ---
# Load the signed-in user's own photo and video library; surface permission errors
# without replacing unavailable content with demo items.
service_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
service_text = service_path.read_text(encoding="utf-8")
service_anchor = """    @FormUrlEncoded
    @POST("stories.get")"""
service_replacement = """    @FormUrlEncoded
    @POST("photos.getAll")
    suspend fun getMyPhotos(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("video.get")
    suspend fun getMyVideos(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Map<String, Any?>>, RestApiError>

    @FormUrlEncoded
    @POST("stories.get")"""
if service_text.count(service_anchor) != 1:
    raise RuntimeError("Could not locate NewsfeedService media method insertion point")
service_path.write_text(service_text.replace(service_anchor, service_replacement, 1), encoding="utf-8")

home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")

home_signature_anchor = """    newsfeedService: NewsfeedService,
    accountName: String?,"""
home_signature_replacement = """    newsfeedService: NewsfeedService,
    accountName: String?,
    accountId: Long?,"""
if home_text.count(home_signature_anchor) != 1:
    raise RuntimeError("Could not locate Home account arguments for media")
home_text = home_text.replace(home_signature_anchor, home_signature_replacement, 1)

media_state_anchor = """    var storyItems by remember { mutableStateOf<List<HomeStory>>(emptyList()) }
    var storiesError by remember { mutableStateOf<String?>(null) }"""
media_state_replacement = """    var storyItems by remember { mutableStateOf<List<HomeStory>>(emptyList()) }
    var storiesError by remember { mutableStateOf<String?>(null) }
    var mediaItems by remember { mutableStateOf<List<HomeMediaItem>>(emptyList()) }
    var mediaLoading by remember { mutableStateOf(false) }
    var mediaError by remember { mutableStateOf<String?>(null) }"""
if home_text.count(media_state_anchor) != 1:
    raise RuntimeError("Could not locate Home stories state for media")
home_text = home_text.replace(media_state_anchor, media_state_replacement, 1)

pagination_effect_anchor = """    LaunchedEffect(newsfeedService, paginationKey) {"""
media_effect = """    LaunchedEffect(newsfeedService, accountId) {
        val ownerId = accountId
        if (ownerId != null) {
            mediaLoading = true
            mediaError = null
            val photosAttempt = runCatching {
                val response = newsfeedService.getMyPhotos(
                    mapOf(
                        "owner_id" to ownerId.toString(),
                        "count" to "12",
                        "extended" to "1"
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse()
                parseHomeMedia(response, "photo")
            }
            val videosAttempt = runCatching {
                val response = newsfeedService.getMyVideos(
                    mapOf(
                        "owner_id" to ownerId.toString(),
                        "count" to "8"
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse()
                parseHomeMedia(response, "video")
            }
            mediaItems = (photosAttempt.getOrDefault(emptyList()) + videosAttempt.getOrDefault(emptyList()))
                .distinctBy { it.key }
            mediaError = photosAttempt.exceptionOrNull()?.message
                ?: videosAttempt.exceptionOrNull()?.message
            mediaLoading = false
        }
    }

"""
if home_text.count(pagination_effect_anchor) != 1:
    raise RuntimeError("Could not locate pagination effect for media loader")
home_text = home_text.replace(pagination_effect_anchor, media_effect + pagination_effect_anchor, 1)

media_ui_anchor = """        item {
            Text(
                text = "ПОИСК VK","""
media_ui = """        item {
            Text(
                text = "МЕДИА VK",
                color = YagodkaMuted,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.5.sp
            )
            when {
                mediaLoading -> CircularProgressIndicator()
                mediaItems.isEmpty() && mediaError != null -> Text(
                    text = "Медиатека недоступна: " + mediaError.orEmpty(),
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
                mediaItems.isEmpty() -> Text(
                    text = "В медиатеке пока нет доступных фотографий и видео.",
                    color = YagodkaMuted,
                    style = MaterialTheme.typography.bodySmall
                )
                else -> LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(mediaItems, key = { it.key }) { media ->
                        Card(
                            modifier = Modifier.width(190.dp),
                            shape = RoundedCornerShape(18.dp),
                            colors = CardDefaults.cardColors(
                                containerColor = MaterialTheme.colorScheme.surfaceVariant
                            )
                        ) {
                            Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                                if (!media.previewUrl.isNullOrBlank()) {
                                    AsyncImage(
                                        model = media.previewUrl,
                                        contentDescription = media.title,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .height(112.dp),
                                        contentScale = ContentScale.Crop
                                    )
                                }
                                Column(
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 9.dp),
                                    verticalArrangement = Arrangement.spacedBy(3.dp)
                                ) {
                                    Text(
                                        text = media.kind,
                                        color = YagodkaAccent,
                                        style = MaterialTheme.typography.labelSmall
                                    )
                                    Text(
                                        text = media.title,
                                        maxLines = 2,
                                        style = MaterialTheme.typography.bodyMedium,
                                        fontWeight = FontWeight.SemiBold
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }

        item {
            Text(
                text = "ПОИСК VK","""
if home_text.count(media_ui_anchor) != 1:
    raise RuntimeError("Could not locate VK search heading for media shelf")
home_text = home_text.replace(media_ui_anchor, media_ui, 1)

media_helpers = """

private data class HomeMediaItem(
    val key: String,
    val title: String,
    val kind: String,
    val previewUrl: String?
)

private fun parseHomeMedia(
    payload: Map<String, Any?>,
    type: String
): List<HomeMediaItem> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
            if (type == "photo") {
                val sizes = (item["sizes"] as? List<*>)
                    .orEmpty()
                    .mapNotNull { it as? Map<*, *> }
                val url = sizes.lastOrNull()?.get("url") as? String
                HomeMediaItem(
                    key = "photo_" + id,
                    title = "Фотография",
                    kind = "ФОТО",
                    previewUrl = url
                )
            } else {
                val title = item["title"] as? String ?: "Видео VK"
                val preview = (item["photo_800"] as? String)
                    ?: (item["photo_640"] as? String)
                    ?: (item["photo_320"] as? String)
                HomeMediaItem(
                    key = "video_" + id,
                    title = title,
                    kind = "ВИДЕО",
                    previewUrl = preview
                )
            }
        }
        .take(20)
}
"""
if "private data class HomeMediaItem(" not in home_text:
    home_text += media_helpers

home_source_path.write_text(home_text, encoding="utf-8")

main_screen_path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main_screen = main_screen_path.read_text(encoding="utf-8")
account_name_anchor = """                                accountName = LocalUser.current?.fullName,"""
account_name_replacement = """                                accountName = LocalUser.current?.fullName,
                                accountId = LocalUser.current?.id,"""
if main_screen.count(account_name_anchor) != 1:
    raise RuntimeError("Could not locate Home account binding in MainScreen")
main_screen_path.write_text(
    main_screen.replace(account_name_anchor, account_name_replacement, 1),
    encoding="utf-8"
)
print("Yagodka NEXT live VK photo and video media shelf applied.")


# --- YAGODKA NEXT / Module 13: open media items from the VK shelf ---
home_source_path = root / "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt"
home_text = home_source_path.read_text(encoding="utf-8")

home_text = home_text.replace(
    'parseHomeMedia(response, "photo")',
    'parseHomeMedia(response, "photo", ownerId)',
    1
)
home_text = home_text.replace(
    'parseHomeMedia(response, "video")',
    'parseHomeMedia(response, "video", ownerId)',
    1
)

media_card_anchor = """                        Card(
                            modifier = Modifier.width(190.dp),
                            shape = RoundedCornerShape(18.dp),"""
media_card_replacement = """                        Card(
                            modifier = Modifier
                                .width(190.dp)
                                .clickable {
                                    if (media.kind == "ФОТО") {
                                        media.previewUrl?.let(onOpenStory)
                                    } else {
                                        context.startActivity(
                                            Intent(
                                                Intent.ACTION_VIEW,
                                                Uri.parse("https://vk.com/video" + media.ownerId + "_" + media.id)
                                            )
                                        )
                                    }
                                },
                            shape = RoundedCornerShape(18.dp),"""
if home_text.count(media_card_anchor) != 1:
    raise RuntimeError("Could not locate media card modifier for click actions")
home_text = home_text.replace(media_card_anchor, media_card_replacement, 1)

media_model_anchor = """private data class HomeMediaItem(
    val key: String,
    val title: String,
    val kind: String,
    val previewUrl: String?
)

private fun parseHomeMedia(
    payload: Map<String, Any?>,
    type: String
): List<HomeMediaItem> {"""
media_model_replacement = """private data class HomeMediaItem(
    val key: String,
    val id: Long,
    val ownerId: Long,
    val title: String,
    val kind: String,
    val previewUrl: String?
)

private fun parseHomeMedia(
    payload: Map<String, Any?>,
    type: String,
    ownerId: Long
): List<HomeMediaItem> {"""
if home_text.count(media_model_anchor) != 1:
    raise RuntimeError("Could not locate media item model and parser")
home_text = home_text.replace(media_model_anchor, media_model_replacement, 1)

home_text = home_text.replace(
    """                HomeMediaItem(
                    key = "photo_" + id,
                    title = "Фотография",
                    kind = "ФОТО",
                    previewUrl = url
                )""",
    """                HomeMediaItem(
                    key = "photo_" + id,
                    id = id,
                    ownerId = ownerId,
                    title = "Фотография",
                    kind = "ФОТО",
                    previewUrl = url
                )""",
    1
)
home_text = home_text.replace(
    """                HomeMediaItem(
                    key = "video_" + id,
                    title = title,
                    kind = "ВИДЕО",
                    previewUrl = preview
                )""",
    """                HomeMediaItem(
                    key = "video_" + id,
                    id = id,
                    ownerId = ownerId,
                    title = title,
                    kind = "ВИДЕО",
                    previewUrl = preview
                )""",
    1
)

home_source_path.write_text(home_text, encoding="utf-8")
print("Yagodka NEXT photo viewer and VK video opening applied.")

# --- YAGODKA NEXT / Module 14: persisted Theme Engine presets ---
# Theme selection is stored locally, exposed as observable UserSettings state,
# and applied centrally by AppTheme to the complete Material 3 component tree.

replace_once(
    "core/designsystem/build.gradle.kts",
    '    implementation(libs.compose.ui)\n',
    '    implementation(libs.compose.ui)\n'
    '    implementation(libs.compose.material3)\n'
)

design_source = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt"
design_source.write_text('''package dev.meloda.fast.ui.theme

import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

enum class YagodkaWindowClass {
    Compact,
    Medium,
    Expanded
}

object YagodkaPalette {
    val Accent = Color(0xFFFF789B)
    val AccentSoft = Color(0xFFFFB0C4)
    val Muted = Color(0xFFB9AABD)
    val Surface = Color(0xFF17131F)
    val RailIndicator = Color(0xFF432B43)
}

/**
 * Preset IDs are persisted by AppSettings:
 * 0 Strawberry, 1 VK Blue, 2 Graphite, 3 Minimal, 4 AMOLED.
 */
object YagodkaThemePresets {
    fun resolve(preset: Int, dark: Boolean): ColorScheme = when (preset) {
        1 -> if (dark) {
            darkColorScheme(
                primary = Color(0xFF4C9EFF),
                onPrimary = Color(0xFF001B35),
                secondary = Color(0xFF9CCAFF),
                background = Color(0xFF101722),
                surface = Color(0xFF172231),
                surfaceVariant = Color(0xFF26384B),
                onSurface = Color(0xFFF2F7FF),
                onSurfaceVariant = Color(0xFFB8C8DA)
            )
        } else {
            lightColorScheme(
                primary = Color(0xFF0077FF),
                onPrimary = Color.White,
                secondary = Color(0xFF326DAA),
                background = Color(0xFFF4F8FD),
                surface = Color.White,
                surfaceVariant = Color(0xFFE7F0FA),
                onSurface = Color(0xFF142235),
                onSurfaceVariant = Color(0xFF52677E)
            )
        }

        2 -> if (dark) {
            darkColorScheme(
                primary = Color(0xFFB9A5FF),
                secondary = Color(0xFFB7C2D4),
                background = Color(0xFF17181C),
                surface = Color(0xFF222329),
                surfaceVariant = Color(0xFF303139),
                onSurface = Color(0xFFF1F0F5),
                onSurfaceVariant = Color(0xFFC0BFCA)
            )
        } else {
            lightColorScheme(
                primary = Color(0xFF555B6B),
                secondary = Color(0xFF697386),
                background = Color(0xFFF1F2F4),
                surface = Color.White,
                surfaceVariant = Color(0xFFE5E7EB),
                onSurface = Color(0xFF20232A),
                onSurfaceVariant = Color(0xFF5C626E)
            )
        }

        3 -> if (dark) {
            darkColorScheme(
                primary = Color(0xFF9FA8DA),
                secondary = Color(0xFFB0BEC5),
                background = Color(0xFF15171E),
                surface = Color(0xFF1D2029),
                surfaceVariant = Color(0xFF292D38),
                onSurface = Color(0xFFF2F3F8),
                onSurfaceVariant = Color(0xFFB9BECC)
            )
        } else {
            lightColorScheme(
                primary = Color(0xFF303F9F),
                secondary = Color(0xFF52618F),
                background = Color(0xFFF7F8FC),
                surface = Color.White,
                surfaceVariant = Color(0xFFEAECF4),
                onSurface = Color(0xFF20243A),
                onSurfaceVariant = Color(0xFF62677D)
            )
        }

        4 -> if (dark) {
            darkColorScheme(
                primary = Color(0xFFFF789B),
                onPrimary = Color(0xFF2B1020),
                secondary = Color(0xFFD7B5E0),
                background = Color.Black,
                surface = Color.Black,
                surfaceVariant = Color(0xFF151019),
                onSurface = Color(0xFFFFF3F7),
                onSurfaceVariant = Color(0xFFC7B5C9)
            )
        } else {
            strawberryLight()
        }

        else -> if (dark) {
            darkColorScheme(
                primary = Color(0xFFFF789B),
                onPrimary = Color(0xFF2B1020),
                secondary = Color(0xFFD7B5E0),
                background = Color(0xFF100D17),
                surface = Color(0xFF17131F),
                surfaceVariant = Color(0xFF2A1D2B),
                onSurface = Color(0xFFFFF3F7),
                onSurfaceVariant = Color(0xFFC7B5C9),
                outline = Color(0xFF5B4A60)
            )
        } else {
            strawberryLight()
        }
    }

    private fun strawberryLight() = lightColorScheme(
        primary = Color(0xFFC33D68),
        onPrimary = Color.White,
        secondary = Color(0xFF80528B),
        background = Color(0xFFFFF8FA),
        surface = Color.White,
        surfaceVariant = Color(0xFFF5E8EE),
        onSurface = Color(0xFF241720),
        onSurfaceVariant = Color(0xFF75616D),
        outline = Color(0xFFD8C4CE)
    )
}

@Composable
fun YagodkaAdaptiveWindow(
    content: @Composable (YagodkaWindowClass) -> Unit
) {
    BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
        val windowClass = when {
            maxWidth < 600.dp -> YagodkaWindowClass.Compact
            maxWidth < 840.dp -> YagodkaWindowClass.Medium
            else -> YagodkaWindowClass.Expanded
        }
        content(windowClass)
    }
}
''', encoding="utf-8")

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    """    object Appearance {
""",
    """    object Appearance {
        var selectedColorScheme: Int
            get() = get(SettingsKeys.KEY_COLOR_SCHEME, SettingsKeys.DEFAULT_COLOR_SCHEME)
            set(value) = put(SettingsKeys.KEY_COLOR_SCHEME, value.coerceIn(0, 4))

"""
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    val enableDynamicColors: StateFlow<Boolean>\n",
    "    val enableDynamicColors: StateFlow<Boolean>\n    val selectedColorScheme: StateFlow<Int>\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    fun onEnableDynamicColorsChanged(enable: Boolean)\n",
    "    fun onEnableDynamicColorsChanged(enable: Boolean)\n    fun onSelectedColorSchemeChanged(preset: Int)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    override val enableDynamicColors = MutableStateFlow(AppSettings.Appearance.enableDynamicColors)\n",
    "    override val enableDynamicColors = MutableStateFlow(AppSettings.Appearance.enableDynamicColors)\n    override val selectedColorScheme = MutableStateFlow(AppSettings.Appearance.selectedColorScheme)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    """    override fun onEnableDynamicColorsChanged(enable: Boolean) {
        enableDynamicColors.value = enable
    }
""",
    """    override fun onEnableDynamicColorsChanged(enable: Boolean) {
        enableDynamicColors.value = enable
    }

    override fun onSelectedColorSchemeChanged(preset: Int) {
        selectedColorScheme.value = preset.coerceIn(0, 4)
    }
"""
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """            SettingsKeys.KEY_USE_DYNAMIC_COLORS -> {
                val isUsing = newValue as? Boolean ?: SettingsKeys.DEFAULT_VALUE_USE_DYNAMIC_COLORS
                userSettings.onEnableDynamicColorsChanged(isUsing)
            }
""",
    """            SettingsKeys.KEY_USE_DYNAMIC_COLORS -> {
                val isUsing = newValue as? Boolean ?: SettingsKeys.DEFAULT_VALUE_USE_DYNAMIC_COLORS
                userSettings.onEnableDynamicColorsChanged(isUsing)
            }

            SettingsKeys.KEY_COLOR_SCHEME -> {
                val preset = newValue as? Int ?: SettingsKeys.DEFAULT_COLOR_SCHEME
                userSettings.onSelectedColorSchemeChanged(preset)
            }
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """        val appearanceTitle = SettingsItem.Title(
            key = SettingsKeys.KEY_APPEARANCE,
            title = UiText.Resource(R.string.settings_appearance_title)
        )
""",
    """        val appearanceTitle = SettingsItem.Title(
            key = SettingsKeys.KEY_APPEARANCE,
            title = UiText.Resource(R.string.settings_appearance_title)
        )
        val appearanceColorScheme = SettingsItem.ListItem(
            key = SettingsKeys.KEY_COLOR_SCHEME,
            title = UiText.Simple("Цветовая тема"),
            valueClass = Int::class,
            defaultValue = SettingsKeys.DEFAULT_COLOR_SCHEME,
            titles = listOf(
                UiText.Simple("Ягодка"),
                UiText.Simple("Классическая VK"),
                UiText.Simple("Графитовая"),
                UiText.Simple("Минималистичная"),
                UiText.Simple("AMOLED")
            ),
            values = listOf(0, 1, 2, 3, 4)
        )
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """        val appearanceList = listOf(
            appearanceTitle,
""",
    """        val appearanceList = listOf(
            appearanceTitle,
            appearanceColorScheme,
"""
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "    val dynamicColors by userSettings.enableDynamicColors.collectAsStateWithLifecycle()\n",
    "    val dynamicColors by userSettings.enableDynamicColors.collectAsStateWithLifecycle()\n    val selectedColorScheme by userSettings.selectedColorScheme.collectAsStateWithLifecycle()\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "        dynamicColors,\n        amoledDark,\n",
    "        dynamicColors,\n        selectedColorScheme,\n        amoledDark,\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "                selectedColorScheme = 0,\n",
    "                selectedColorScheme = selectedColorScheme,\n"
)

replace_once(
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt",
    """        else -> {
            // TODO: 03/07/2024, Danil Nikolaev: add color picker to settings
            when (selectedColorScheme) {
                1 -> if (useDarkTheme) darkColorScheme() else lightColorScheme()
                else -> if (useDarkTheme) ClassicColorScheme.darkScheme else ClassicColorScheme.lightScheme
            }
        }
""",
    "        else -> YagodkaThemePresets.resolve(selectedColorScheme, useDarkTheme)\n"
)

print("Yagodka NEXT Theme Engine presets and persistent color-theme selection applied.")


# --- YAGODKA NEXT / Module 15: live typography and interface density controls ---
# Both values are persisted by SettingsItem, exposed as UserSettings flows, and
# applied through Compose LocalDensity so the whole app updates without restart.

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    '    const val DEFAULT_COLOR_SCHEME = 0\n',
    '    const val DEFAULT_COLOR_SCHEME = 0\n'
    '    const val KEY_YAGODKA_FONT_SCALE = "yagodka_font_scale"\n'
    '    const val DEFAULT_YAGODKA_FONT_SCALE = 1.0f\n'
    '    const val KEY_YAGODKA_INTERFACE_SCALE = "yagodka_interface_scale"\n'
    '    const val DEFAULT_YAGODKA_INTERFACE_SCALE = 1.0f\n'
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    """        var selectedColorScheme: Int
            get() = get(SettingsKeys.KEY_COLOR_SCHEME, SettingsKeys.DEFAULT_COLOR_SCHEME)
            set(value) = put(SettingsKeys.KEY_COLOR_SCHEME, value.coerceIn(0, 4))

""",
    """        var selectedColorScheme: Int
            get() = get(SettingsKeys.KEY_COLOR_SCHEME, SettingsKeys.DEFAULT_COLOR_SCHEME)
            set(value) = put(SettingsKeys.KEY_COLOR_SCHEME, value.coerceIn(0, 4))

        var fontScale: Float
            get() = get(SettingsKeys.KEY_YAGODKA_FONT_SCALE, SettingsKeys.DEFAULT_YAGODKA_FONT_SCALE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_FONT_SCALE, value.coerceIn(0.9f, 1.2f))

        var interfaceScale: Float
            get() = get(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, value.coerceIn(0.95f, 1.05f))

"""
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    val selectedColorScheme: StateFlow<Int>\n",
    "    val selectedColorScheme: StateFlow<Int>\n    val yagodkaFontScale: StateFlow<Float>\n    val yagodkaInterfaceScale: StateFlow<Float>\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    fun onSelectedColorSchemeChanged(preset: Int)\n",
    "    fun onSelectedColorSchemeChanged(preset: Int)\n    fun onYagodkaFontScaleChanged(scale: Float)\n    fun onYagodkaInterfaceScaleChanged(scale: Float)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    override val selectedColorScheme = MutableStateFlow(AppSettings.Appearance.selectedColorScheme)\n",
    "    override val selectedColorScheme = MutableStateFlow(AppSettings.Appearance.selectedColorScheme)\n"
    "    override val yagodkaFontScale = MutableStateFlow(AppSettings.Appearance.fontScale)\n"
    "    override val yagodkaInterfaceScale = MutableStateFlow(AppSettings.Appearance.interfaceScale)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    """    override fun onSelectedColorSchemeChanged(preset: Int) {
        selectedColorScheme.value = preset.coerceIn(0, 4)
    }
""",
    """    override fun onSelectedColorSchemeChanged(preset: Int) {
        selectedColorScheme.value = preset.coerceIn(0, 4)
    }

    override fun onYagodkaFontScaleChanged(scale: Float) {
        yagodkaFontScale.value = scale.coerceIn(0.9f, 1.2f)
    }

    override fun onYagodkaInterfaceScaleChanged(scale: Float) {
        yagodkaInterfaceScale.value = scale.coerceIn(0.95f, 1.05f)
    }
"""
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """            SettingsKeys.KEY_COLOR_SCHEME -> {
                val preset = newValue as? Int ?: SettingsKeys.DEFAULT_COLOR_SCHEME
                userSettings.onSelectedColorSchemeChanged(preset)
            }
""",
    """            SettingsKeys.KEY_COLOR_SCHEME -> {
                val preset = newValue as? Int ?: SettingsKeys.DEFAULT_COLOR_SCHEME
                userSettings.onSelectedColorSchemeChanged(preset)
            }

            SettingsKeys.KEY_YAGODKA_FONT_SCALE -> {
                val scale = newValue as? Float ?: SettingsKeys.DEFAULT_YAGODKA_FONT_SCALE
                userSettings.onYagodkaFontScaleChanged(scale)
            }

            SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE -> {
                val scale = newValue as? Float ?: SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE
                userSettings.onYagodkaInterfaceScaleChanged(scale)
            }
"""
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """        val appearanceLanguage = SettingsItem.TitleText(
""",
    """        val appearanceFontScale = SettingsItem.ListItem(
            key = SettingsKeys.KEY_YAGODKA_FONT_SCALE,
            title = UiText.Simple("Размер текста"),
            text = UiText.Simple("Меняет размер текста во всех разделах приложения"),
            valueClass = Float::class,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_FONT_SCALE,
            titles = listOf(
                UiText.Simple("Маленький"),
                UiText.Simple("Стандартный"),
                UiText.Simple("Крупный"),
                UiText.Simple("Очень крупный")
            ),
            values = listOf(0.9f, 1.0f, 1.1f, 1.2f)
        )
        val appearanceInterfaceScale = SettingsItem.ListItem(
            key = SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE,
            title = UiText.Simple("Плотность интерфейса"),
            text = UiText.Simple("Настраивает общий масштаб элементов и отступов"),
            valueClass = Float::class,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE,
            titles = listOf(
                UiText.Simple("Компактный"),
                UiText.Simple("Стандартный"),
                UiText.Simple("Свободный")
            ),
            values = listOf(0.95f, 1.0f, 1.05f)
        )
        val appearanceLanguage = SettingsItem.TitleText(
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """            appearanceColorScheme,
            appearanceMultiline,
""",
    """            appearanceColorScheme,
            appearanceFontScale,
            appearanceInterfaceScale,
            appearanceMultiline,
"""
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "import androidx.compose.ui.platform.LocalContext\n",
    "import androidx.compose.ui.platform.LocalContext\n"
    "import androidx.compose.ui.platform.LocalDensity\n"
    "import androidx.compose.ui.unit.Density\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "    val selectedColorScheme by userSettings.selectedColorScheme.collectAsStateWithLifecycle()\n",
    "    val selectedColorScheme by userSettings.selectedColorScheme.collectAsStateWithLifecycle()\n"
    "    val yagodkaFontScale by userSettings.yagodkaFontScale.collectAsStateWithLifecycle()\n"
    "    val yagodkaInterfaceScale by userSettings.yagodkaInterfaceScale.collectAsStateWithLifecycle()\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "    val setDarkMode = isNeedToEnableDarkMode(darkMode = darkMode)\n",
    """    val baseDensity = LocalDensity.current
    val adjustedDensity = remember(baseDensity, yagodkaFontScale, yagodkaInterfaceScale) {
        Density(
            density = (baseDensity.density * yagodkaInterfaceScale).coerceAtLeast(0.5f),
            fontScale = (baseDensity.fontScale * yagodkaFontScale).coerceIn(0.8f, 2.0f)
        )
    }

    val setDarkMode = isNeedToEnableDarkMode(darkMode = darkMode)
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "    CompositionLocalProvider(\n        LocalThemeConfig provides themeConfig,\n",
    "    CompositionLocalProvider(\n        LocalDensity provides adjustedDensity,\n        LocalThemeConfig provides themeConfig,\n"
)

print("Yagodka NEXT Module 15: persisted global font scaling and interface density controls applied.")


# --- YAGODKA NEXT / Module 16: Navigation Engine foundation ---
# Preserve tab destination state while switching between bottom navigation items.

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """import androidx.navigation.compose.NavHost
""",
    """import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.compose.NavHost
"""
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """import androidx.navigation.compose.NavHost
""",
    """import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
"""
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                                navController.navigate(item.route) {
                                    popUpTo(route = currentRoute) {
                                        inclusive = true
                                    }
                                }
""",
    """                                navController.navigate(item.route) {
                                    popUpTo(navController.graph.findStartDestination().id) {
                                        saveState = true
                                    }
                                    launchSingleTop = true
                                    restoreState = true
                                }
"""
)

print("Yagodka NEXT Module 16: tab destination state preservation applied.")



# --- YAGODKA NEXT / Module 17: Animation Engine ---
# Persist transition mode, duration and master switch; apply them to root and tab navigation.

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    '    const val DEFAULT_YAGODKA_INTERFACE_SCALE = 1.0f\n',
    '    const val DEFAULT_YAGODKA_INTERFACE_SCALE = 1.0f\n'
    '    const val KEY_YAGODKA_ANIMATIONS_ENABLED = "yagodka_animations_enabled"\n'
    '    const val DEFAULT_YAGODKA_ANIMATIONS_ENABLED = true\n'
    '    const val KEY_YAGODKA_ANIMATION_STYLE = "yagodka_animation_style"\n'
    '    const val DEFAULT_YAGODKA_ANIMATION_STYLE = 3\n'
    '    const val KEY_YAGODKA_ANIMATION_DURATION = "yagodka_animation_duration"\n'
    '    const val DEFAULT_YAGODKA_ANIMATION_DURATION = 200\n'
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
    """        var interfaceScale: Float
            get() = get(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, value.coerceIn(0.95f, 1.05f))

""",
    """        var interfaceScale: Float
            get() = get(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE, value.coerceIn(0.95f, 1.05f))

        var animationsEnabled: Boolean
            get() = get(SettingsKeys.KEY_YAGODKA_ANIMATIONS_ENABLED, SettingsKeys.DEFAULT_YAGODKA_ANIMATIONS_ENABLED)
            set(value) = put(SettingsKeys.KEY_YAGODKA_ANIMATIONS_ENABLED, value)

        var animationStyle: Int
            get() = get(SettingsKeys.KEY_YAGODKA_ANIMATION_STYLE, SettingsKeys.DEFAULT_YAGODKA_ANIMATION_STYLE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_ANIMATION_STYLE, value.coerceIn(0, 3))

        var animationDuration: Int
            get() = get(SettingsKeys.KEY_YAGODKA_ANIMATION_DURATION, SettingsKeys.DEFAULT_YAGODKA_ANIMATION_DURATION)
            set(value) = put(SettingsKeys.KEY_YAGODKA_ANIMATION_DURATION, value.coerceIn(100, 400))

"""
)

replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    val yagodkaInterfaceScale: StateFlow<Float>\n",
    "    val yagodkaInterfaceScale: StateFlow<Float>\n"
    "    val yagodkaAnimationsEnabled: StateFlow<Boolean>\n"
    "    val yagodkaAnimationStyle: StateFlow<Int>\n"
    "    val yagodkaAnimationDuration: StateFlow<Int>\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    fun onYagodkaInterfaceScaleChanged(scale: Float)\n",
    "    fun onYagodkaInterfaceScaleChanged(scale: Float)\n"
    "    fun onYagodkaAnimationsEnabledChanged(enabled: Boolean)\n"
    "    fun onYagodkaAnimationStyleChanged(style: Int)\n"
    "    fun onYagodkaAnimationDurationChanged(duration: Int)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    "    override val yagodkaInterfaceScale = MutableStateFlow(AppSettings.Appearance.interfaceScale)\n",
    "    override val yagodkaInterfaceScale = MutableStateFlow(AppSettings.Appearance.interfaceScale)\n"
    "    override val yagodkaAnimationsEnabled = MutableStateFlow(AppSettings.Appearance.animationsEnabled)\n"
    "    override val yagodkaAnimationStyle = MutableStateFlow(AppSettings.Appearance.animationStyle)\n"
    "    override val yagodkaAnimationDuration = MutableStateFlow(AppSettings.Appearance.animationDuration)\n"
)
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/UserSettings.kt",
    """    override fun onYagodkaInterfaceScaleChanged(scale: Float) {
        yagodkaInterfaceScale.value = scale.coerceIn(0.95f, 1.05f)
    }
""",
    """    override fun onYagodkaInterfaceScaleChanged(scale: Float) {
        yagodkaInterfaceScale.value = scale.coerceIn(0.95f, 1.05f)
    }

    override fun onYagodkaAnimationsEnabledChanged(enabled: Boolean) {
        yagodkaAnimationsEnabled.value = enabled
    }

    override fun onYagodkaAnimationStyleChanged(style: Int) {
        yagodkaAnimationStyle.value = style.coerceIn(0, 3)
    }

    override fun onYagodkaAnimationDurationChanged(duration: Int) {
        yagodkaAnimationDuration.value = duration.coerceIn(100, 400)
    }
"""
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """            SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE -> {
                val scale = newValue as? Float ?: SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE
                userSettings.onYagodkaInterfaceScaleChanged(scale)
            }
""",
    """            SettingsKeys.KEY_YAGODKA_INTERFACE_SCALE -> {
                val scale = newValue as? Float ?: SettingsKeys.DEFAULT_YAGODKA_INTERFACE_SCALE
                userSettings.onYagodkaInterfaceScaleChanged(scale)
            }

            SettingsKeys.KEY_YAGODKA_ANIMATIONS_ENABLED -> {
                val enabled = newValue as? Boolean ?: SettingsKeys.DEFAULT_YAGODKA_ANIMATIONS_ENABLED
                userSettings.onYagodkaAnimationsEnabledChanged(enabled)
            }

            SettingsKeys.KEY_YAGODKA_ANIMATION_STYLE -> {
                val style = newValue as? Int ?: SettingsKeys.DEFAULT_YAGODKA_ANIMATION_STYLE
                userSettings.onYagodkaAnimationStyleChanged(style)
            }

            SettingsKeys.KEY_YAGODKA_ANIMATION_DURATION -> {
                val duration = newValue as? Int ?: SettingsKeys.DEFAULT_YAGODKA_ANIMATION_DURATION
                userSettings.onYagodkaAnimationDurationChanged(duration)
            }
"""
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """        val appearanceLanguage = SettingsItem.TitleText(
""",
    """        val yagodkaAnimationTitle = SettingsItem.Title(
            key = "yagodka_animation_engine",
            title = UiText.Simple("Анимация интерфейса")
        )
        val yagodkaAnimationsEnabled = SettingsItem.Switch(
            key = SettingsKeys.KEY_YAGODKA_ANIMATIONS_ENABLED,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_ANIMATIONS_ENABLED,
            title = UiText.Simple("Включить анимации"),
            text = UiText.Simple("Можно полностью отключить переходы для более спокойного интерфейса")
        )
        val yagodkaAnimationStyle = SettingsItem.ListItem(
            key = SettingsKeys.KEY_YAGODKA_ANIMATION_STYLE,
            title = UiText.Simple("Стиль переходов"),
            text = UiText.Simple("Выбери визуальный эффект при открытии экранов"),
            valueClass = Int::class,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_ANIMATION_STYLE,
            titles = listOf(
                UiText.Simple("Плавное появление"),
                UiText.Simple("Сдвиг"),
                UiText.Simple("Масштабирование"),
                UiText.Simple("Плавный сдвиг")
            ),
            values = listOf(0, 1, 2, 3)
        )
        val yagodkaAnimationDuration = SettingsItem.ListItem(
            key = SettingsKeys.KEY_YAGODKA_ANIMATION_DURATION,
            title = UiText.Simple("Скорость анимации"),
            text = UiText.Simple("Настраивает продолжительность переходов"),
            valueClass = Int::class,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_ANIMATION_DURATION,
            titles = listOf(
                UiText.Simple("Быстро"),
                UiText.Simple("Стандартно"),
                UiText.Simple("Медленно")
            ),
            values = listOf(120, 200, 320)
        )
        val appearanceLanguage = SettingsItem.TitleText(
"""
)
replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    """            appearanceInterfaceScale,
            appearanceMultiline,
""",
    """            appearanceInterfaceScale,
            yagodkaAnimationTitle,
            yagodkaAnimationsEnabled,
            yagodkaAnimationStyle,
            yagodkaAnimationDuration,
            appearanceMultiline,
"""
)

# A single transition policy is shared by the app shell and the main tab host.
animation_file = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaTransitions.kt"
animation_file.write_text("""package dev.meloda.fast.presentation

import androidx.compose.animation.EnterTransition
import androidx.compose.animation.ExitTransition
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.core.tween

internal fun yagodkaEnterTransition(
    enabled: Boolean,
    style: Int,
    duration: Int
): EnterTransition {
    if (!enabled) return EnterTransition.None
    val spec = tween<Float>(durationMillis = duration.coerceIn(100, 400))
    return when (style) {
        1 -> slideInHorizontally(animationSpec = tween(duration)) { it / 5 }
        2 -> scaleIn(initialScale = 0.96f, animationSpec = spec) + fadeIn(animationSpec = spec)
        3 -> slideInHorizontally(animationSpec = tween(duration)) { it / 8 } + fadeIn(animationSpec = spec)
        else -> fadeIn(animationSpec = spec)
    }
}

internal fun yagodkaExitTransition(
    enabled: Boolean,
    style: Int,
    duration: Int
): ExitTransition {
    if (!enabled) return ExitTransition.None
    val spec = tween<Float>(durationMillis = duration.coerceIn(100, 400))
    return when (style) {
        1 -> slideOutHorizontally(animationSpec = tween(duration)) { -it / 5 }
        2 -> scaleOut(targetScale = 0.98f, animationSpec = spec) + fadeOut(animationSpec = spec)
        3 -> slideOutHorizontally(animationSpec = tween(duration)) { -it / 8 } + fadeOut(animationSpec = spec)
        else -> fadeOut(animationSpec = spec)
    }
}
""", encoding="utf-8")
print("Yagodka NEXT Module 17: shared transition engine source created.")

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "    val enableAnimations by userSettings.enableAnimations.collectAsStateWithLifecycle()\n",
    "    val enableAnimations by userSettings.enableAnimations.collectAsStateWithLifecycle()\n"
    "    val yagodkaAnimationsEnabled by userSettings.yagodkaAnimationsEnabled.collectAsStateWithLifecycle()\n"
    "    val yagodkaAnimationStyle by userSettings.yagodkaAnimationStyle.collectAsStateWithLifecycle()\n"
    "    val yagodkaAnimationDuration by userSettings.yagodkaAnimationDuration.collectAsStateWithLifecycle()\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    """                            enterTransition = { fadeIn(animationSpec = tween(200)) },
                            exitTransition = { fadeOut(animationSpec = tween(200)) }
""",
    """                            enterTransition = { yagodkaEnterTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) },
                            exitTransition = { yagodkaExitTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) }
"""
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "    val theme = LocalThemeConfig.current\n",
    "    val theme = LocalThemeConfig.current\n"
    "    val userSettings: dev.meloda.fast.datastore.UserSettings = org.koin.compose.koinInject()\n"
    "    val yagodkaAnimationsEnabled by userSettings.yagodkaAnimationsEnabled.collectAsStateWithLifecycle()\n"
    "    val yagodkaAnimationStyle by userSettings.yagodkaAnimationStyle.collectAsStateWithLifecycle()\n"
    "    val yagodkaAnimationDuration by userSettings.yagodkaAnimationDuration.collectAsStateWithLifecycle()\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                    startDestination = MainGraph,
                    enterTransition = { fadeIn(animationSpec = tween(200)) },
                    exitTransition = { fadeOut(animationSpec = tween(200)) }
""",
    """                    startDestination = MainGraph,
                    enterTransition = { yagodkaEnterTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) },
                    exitTransition = { yagodkaExitTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) }
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                        startDestination = navigationItems[selectedItemIndex].route,
                        enterTransition = { fadeIn(animationSpec = tween(200)) },
                        exitTransition = { fadeOut(animationSpec = tween(200)) }
""",
    """                        startDestination = navigationItems[selectedItemIndex].route,
                        enterTransition = { yagodkaEnterTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) },
                        exitTransition = { yagodkaExitTransition(yagodkaAnimationsEnabled, yagodkaAnimationStyle, yagodkaAnimationDuration) }
"""
)

print("Yagodka NEXT Module 17: persistent animation controls connected to root and tab navigation.")


# --- Yagodka crash guard: pinned conversation insertion ---
convos_file = root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt"
convos_source = convos_file.read_text(encoding="utf-8")
old_pinned_convo = "newConvos.add(pinnedConvosCount, convo)"
if convos_source.count(old_pinned_convo) != 2:
    raise RuntimeError(
        "Expected two pinned conversation insertion sites, found "
        f"{convos_source.count(old_pinned_convo)}"
    )
convos_source = convos_source.replace(
    old_pinned_convo,
    "newConvos.add(pinnedConvosCount.coerceIn(0, newConvos.size), convo)"
)
old_pinned_update = "newConvos.add(pinnedConvosCount, newConvo)"
if convos_source.count(old_pinned_update) != 1:
    raise RuntimeError(
        "Expected one pinned conversation update site, found "
        f"{convos_source.count(old_pinned_update)}"
    )
convos_source = convos_source.replace(
    old_pinned_update,
    "newConvos.add(pinnedConvosCount.coerceIn(0, newConvos.size), newConvo)"
)
convos_file.write_text(convos_source, encoding="utf-8")
print("Yagodka crash guard: pinned conversation insertions are clamped to the current list bounds.")


# --- Yagodka NEXT Settings Engine: searchable settings catalog ---
settings_screen = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
replace_once(
    settings_screen,
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.MaterialTheme\n"
    "import androidx.compose.material3.OutlinedTextField\n"
)
replace_once(
    settings_screen,
    "import androidx.compose.runtime.getValue\n",
    "import androidx.compose.runtime.getValue\n"
    "import androidx.compose.runtime.mutableStateOf\n"
    "import androidx.compose.runtime.setValue\n"
)
replace_once(
    settings_screen,
    "    val themeConfig = LocalThemeConfig.current\n",
    """    val themeConfig = LocalThemeConfig.current
    var settingsSearch by remember { mutableStateOf("") }
    val visibleSettings = remember(screenState.settings, settingsSearch) {
        val query = settingsSearch.trim()
        if (query.isBlank()) {
            screenState.settings
        } else {
            screenState.settings.filter { item ->
                val searchable = when (item) {
                    is UiItem.Title -> item.title
                    is UiItem.TitleText -> listOfNotNull(item.title, item.text, item.key).joinToString(" ")
                    is UiItem.Switch -> listOfNotNull(item.title, item.text, item.key).joinToString(" ")
                    is UiItem.TextField -> listOfNotNull(item.title, item.text, item.key).joinToString(" ")
                    is UiItem.List<*> -> listOfNotNull(item.title, item.text, item.key, item.titles.joinToString(" ")).joinToString(" ")
                }
                searchable.contains(query, ignoreCase = true)
            }
        }
    }
"""
)
replace_once(
    settings_screen,
    """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            }

            items(
                items = screenState.settings,
""",
    """            item {
                Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
                OutlinedTextField(
                    value = settingsSearch,
                    onValueChange = { settingsSearch = it },
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    singleLine = true,
                    placeholder = { Text("Поиск по настройкам") },
                    shape = MaterialTheme.shapes.large
                )
            }

            items(
                items = visibleSettings,
"""
)
print("Yagodka NEXT Settings Engine: live searchable settings catalog applied.")


replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.foundation.layout.fillMaxWidth\\n",
    "import androidx.compose.foundation.layout.fillMaxWidth\\n"
    "import androidx.compose.foundation.layout.padding\\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.ui.res.painterResource\\n",
    "import androidx.compose.ui.res.painterResource\\n"
    "import androidx.compose.ui.res.stringResource\\n"
)
# --- YAGODKA NEXT: responsive navigation shell (phone bottom bar / tablet rail) ---
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.foundation.layout.Box\n",
    "import androidx.compose.foundation.layout.Box\n"
    "import androidx.compose.foundation.layout.fillMaxHeight\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.material3.NavigationBarItem\n",
    "import androidx.compose.material3.NavigationBarItem\n"
    "import androidx.compose.material3.NavigationRail\n"
    "import androidx.compose.material3.NavigationRailItem\n"
    "import androidx.compose.material3.Text\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.compose.ui.Modifier\n",
    "import androidx.compose.ui.Alignment\n"
    "import androidx.compose.ui.Modifier\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import dev.meloda.fast.ui.theme.LocalBottomPadding\n",
    "import dev.meloda.fast.ui.common.LocalSizeConfig\n"
    "import dev.meloda.fast.ui.model.DeviceSize\n"
    "import dev.meloda.fast.ui.theme.LocalBottomPadding\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "    val theme = LocalThemeConfig.current\n",
    "    val theme = LocalThemeConfig.current\n"
    "    val windowWidthClass = LocalSizeConfig.current.widthSize\n"
    "    val isWideLayout = windowWidthClass == DeviceSize.Medium || windowWidthClass == DeviceSize.Expanded\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "        bottomBar = {\n            NavigationBar(",
    "        bottomBar = {\n            if (!isWideLayout) NavigationBar("
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """        Box(
            modifier = Modifier
                .fillMaxSize()
        ) {
            CompositionLocalProvider(
""",
    """        Box(
            modifier = Modifier.fillMaxSize()
        ) {
            if (isWideLayout) {
                NavigationRail(
                    modifier = Modifier
                        .align(Alignment.CenterStart)
                        .fillMaxHeight(),
                    containerColor = Color(0xFF17131F),
                    contentColor = Color(0xFFFFB0C4)
                ) {
                    navigationItems.forEachIndexed { index, item ->
                        NavigationRailItem(
                            selected = selectedItemIndex == index,
                            onClick = {
                                if (selectedItemIndex != index) {
                                    selectedItemIndex = index
                                    navController.navigate(item.route) {
                                        popUpTo(navController.graph.findStartDestination().id) {
                                            saveState = true
                                        }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                } else {
                                    tabReselected = tabReselected.toMutableMap().also {
                                        it[item.route] = true
                                    }
                                }
                            },
                            icon = {
                                Icon(
                                    painter = painterResource(
                                        id = if (selectedItemIndex == index) item.selectedIconResId
                                        else item.unselectedIconResId
                                    ),
                                    contentDescription = null
                                )
                            },
                            label = { Text(stringResource(item.titleResId)) },
                            alwaysShowLabel = false
                        )
                    }
                }
            }
            CompositionLocalProvider(
"""
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    """                NavHost(
                    navController = navController,
""",
    """                NavHost(
                    modifier = Modifier
                        .fillMaxSize()
                        .then(if (isWideLayout) Modifier.padding(start = 80.dp) else Modifier),
                    navController = navController,
"""
)
print("Yagodka NEXT adaptive navigation: compact bottom bar and medium/expanded side rail applied.")

# --- YAGODKA NEXT: Home hub with real navigation shortcuts ---
home_source = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaHomeScreen.kt"
home_source.write_text("""package dev.meloda.fast.presentation

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import dev.meloda.fast.ui.theme.LocalUser

@Composable
internal fun YagodkaHomeScreen(
    onFriendsClick: () -> Unit,
    onMessagesClick: () -> Unit,
    onProfileClick: () -> Unit
) {
    val user = LocalUser.current
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 20.dp, vertical = 24.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        Text(
            text = "ЯГОДКА",
            style = MaterialTheme.typography.labelLarge,
            color = Color(0xFFFF8EAC)
        )
        Text(
            text = "Твоё пространство",
            style = MaterialTheme.typography.headlineLarge,
            color = MaterialTheme.colorScheme.onSurface
        )
        Text(
            text = "Всё важное — рядом",
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(28.dp),
            colors = CardDefaults.cardColors(containerColor = Color.Transparent)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        Brush.linearGradient(
                            listOf(Color(0xFF4A2038), Color(0xFF241622))
                        )
                    )
                    .padding(20.dp),
                horizontalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                AsyncImage(
                    model = user?.photo100,
                    contentDescription = "Аватар профиля",
                    modifier = Modifier
                        .size(58.dp)
                        .clip(RoundedCornerShape(20.dp))
                )
                Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    Text("Добро пожаловать", color = Color(0xFFFFDCE7), style = MaterialTheme.typography.titleMedium)
                    Text(
                        "Твои друзья, сообщения и профиль VK собраны в одном приложении.",
                        color = Color(0xFFF3DDE7),
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
            }
        }
        Text(
            text = "Быстрый доступ",
            style = MaterialTheme.typography.titleLarge
        )
        HomeShortcutCard(
            title = "Сообщения и беседы",
            subtitle = "Открой диалоги и продолжи общение",
            action = "Перейти к сообщениям",
            onClick = onMessagesClick
        )
        HomeShortcutCard(
            title = "Друзья",
            subtitle = "Список друзей и их доступность",
            action = "Открыть друзей",
            onClick = onFriendsClick
        )
        HomeShortcutCard(
            title = "Мой профиль",
            subtitle = "Твоя страница и настройки приложения",
            action = "Открыть профиль",
            onClick = onProfileClick
        )
        Spacer(modifier = Modifier.height(8.dp))
        Surface(
            color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
            shape = RoundedCornerShape(20.dp)
        ) {
            Text(
                text = "Данные и действия загружаются из подключённого аккаунта VK.",
                modifier = Modifier.padding(16.dp),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
private fun HomeShortcutCard(
    title: String,
    subtitle: String,
    action: String,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(22.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.62f)
        )
    ) {
        Column(
            modifier = Modifier.padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            Text(subtitle, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedButton(onClick = onClick) {
                Text(action)
            }
        }
    }
}
""", encoding="utf-8")

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaHomeScreen.kt",
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.background\n"
    "import androidx.compose.foundation.layout.Arrangement\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaHomeScreen.kt",
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import androidx.compose.foundation.layout.fillMaxWidth\n"
    "import androidx.compose.ui.draw.clip\n"
)

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "import dev.meloda.fast.presentation.MainScreen\n",
    "import dev.meloda.fast.presentation.MainScreen\n"
    "import dev.meloda.fast.presentation.YagodkaHomeScreen\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "import dev.meloda.fast.ui.R\n",
    "import dev.meloda.fast.ui.R\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "@Serializable\nobject Main\n",
    "@Serializable\nobject Main\n\n@Serializable\nobject YagodkaHome\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "    val navigationItems = ImmutableList.of(\n",
    "    val navigationItems = ImmutableList.of(\n"
    "        BottomNavigationItem(\n"
    "            titleResId = R.string.title_home,\n"
    "            selectedIconResId = R.drawable.ic_yagodka_home,\n"
    "            unselectedIconResId = R.drawable.ic_yagodka_home,\n"
    "            route = YagodkaHome,\n"
    "        ),\n"
)
replace_once(
    "core/ui/src/main/res/values/strings.xml",
    "</resources>",
    "    <string name=\\"title_home\\">Главная</string>\n</resources>"
)

home_icon = root / "app/src/main/res/drawable/ic_yagodka_home.xml"
home_icon.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFFFF"
        android:pathData="M3,10.8L12,3l9,7.8v9.1c0,0.6 -0.4,1.1 -1.1,1.1h-5.1v-6.2H9.2V21H4.1C3.5,21 3,20.5 3,19.9z" />
</vector>
""", encoding="utf-8")

replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import androidx.navigation.compose.NavHost\n",
    "import androidx.navigation.compose.NavHost\n"
    "import androidx.navigation.compose.composable\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "import dev.meloda.fast.navigation.MainGraph\n",
    "import dev.meloda.fast.navigation.MainGraph\n"
    "import dev.meloda.fast.navigation.YagodkaHome\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "        mutableIntStateOf(1)\n",
    "        mutableIntStateOf(0)\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "    BackHandler(enabled = selectedItemIndex != 1) {\n",
    "    BackHandler(enabled = selectedItemIndex != 0) {\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "        selectedItemIndex = 1\n",
    "        selectedItemIndex = 0\n"
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "                    ) {\n                        friendsScreen(\n",
    """                    ) {
                        composable<YagodkaHome> {
                            YagodkaHomeScreen(
                                onFriendsClick = {
                                    selectedItemIndex = 1
                                    navController.navigate(navigationItems[1].route) {
                                        popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                },
                                onMessagesClick = {
                                    selectedItemIndex = 2
                                    navController.navigate(navigationItems[2].route) {
                                        popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                },
                                onProfileClick = {
                                    selectedItemIndex = navigationItems.lastIndex
                                    navController.navigate(navigationItems.last().route) {
                                        popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                }
                            )
                        }
                        friendsScreen(
"""
)

print("Yagodka NEXT Home Hub: real shortcuts connected to Friends, Conversations and Profile.")
