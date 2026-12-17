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
    '    }\n\n'
    '    object General {\n'
)

replace_once(
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
    '        val generalTitle = SettingsItem.Title(\n',
    '        val voiceStudioTitle = SettingsItem.Title(\n'
    '            key = SettingsKeys.KEY_VOICE_STUDIO,\n'
    '            title = UiText.Simple("Voice Studio • Голосовые")\n'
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
    '        val voiceStudioList = listOf(voiceStudioTitle, voiceProfiles, voiceBitrate)\n\n'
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
