#!/usr/bin/env python3
"""Complete YAGODKA profile stage one: all menu/profile rows, safe URL opening and real logout confirmation."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# The canonical YAGODKA profile is implemented in com.vknofeelings.app.
# These legacy Kate-style passes target the retired Fast Messenger profile
# screen and are intentionally not run against the canonical application.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger profile pass for canonical YAGODKA.")
    raise SystemExit(0)
relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)


def add_import(line: str, anchor: str = "import androidx.compose.material3.CircularProgressIndicator\n") -> None:
    global source
    if line in source:
        return
    if source.count(anchor) != 1:
        raise RuntimeError(f"{relative}: import anchor missing for {line}")
    source = source.replace(anchor, anchor + line, 1)


for line in (
    "import android.net.Uri\n",
    "import androidx.compose.material3.OutlinedTextField\n",
    "import androidx.compose.material3.OutlinedTextFieldDefaults\n",
    "import androidx.compose.runtime.collectAsState\n",
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.ui.platform.LocalUriHandler\n",
    "import dev.meloda.fast.datastore.SettingsKeys\n",
    "import dev.meloda.fast.settings.SettingsViewModel\n",
    "import dev.meloda.fast.settings.model.SettingsDialog\n",
    "import dev.meloda.fast.settings.model.SettingsEffect\n",
    "import dev.meloda.fast.settings.model.SettingsIntent\n",
    "import dev.meloda.fast.settings.model.SettingsNavigationIntent\n",
    "import org.koin.androidx.compose.koinViewModel\n",
    "import kotlinx.coroutines.flow.collect\n",
):
    add_import(line)

replace_once(
    "    var showDetails by remember { mutableStateOf(false) }\n",
    "    var showDetails by remember { mutableStateOf(false) }\n"
    "    var profileNotice by remember { mutableStateOf<String?>(null) }\n"
    "    var profileNoticeOpenSettings by remember { mutableStateOf(false) }\n",
    "profile notice state"
)
replace_once(
    "        LazyColumn(\n            modifier = Modifier.fillMaxSize().statusBarsPadding(),",
    """        if (profileNotice != null) {
            AlertDialog(
                onDismissRequest = {
                    profileNotice = null
                    profileNoticeOpenSettings = false
                },
                title = { Text("Раздел профиля", color = MainText) },
                text = { Text(profileNotice.orEmpty(), color = MutedText) },
                confirmButton = {
                    TextButton(onClick = {
                        val openSettings = profileNoticeOpenSettings
                        profileNotice = null
                        profileNoticeOpenSettings = false
                        if (openSettings) onSettingsButtonClicked()
                    }) {
                        Text(if (profileNoticeOpenSettings) "Настройки" else "Закрыть", color = Pink)
                    }
                },
                dismissButton = {
                    if (profileNoticeOpenSettings) {
                        TextButton(onClick = {
                            profileNotice = null
                            profileNoticeOpenSettings = false
                        }) { Text("Отмена", color = MutedText) }
                    }
                },
                containerColor = Color(0xF40E0810),
                titleContentColor = MainText,
                textContentColor = MutedText,
                shape = RoundedCornerShape(20.dp)
            )
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize().statusBarsPadding(),""",
    "profile notice dialog"
)

detail_anchor = """            item {
                YagodkaPanel(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp).clickable { showDetails = !showDetails },"""
profile_rows = """            if (screenState.isOwnProfile) {
            item {
                Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
                    ProfileActionRow("♙", "Друзья", onOpenFriends)
                    ProfileActionRow("▤", "Стена") {
                        profileNotice = "Отдельный экран личной стены пользователя в текущей сборке отсутствует."
                    }
                    ProfileActionRow("▦", "Группы / Сообщества", onOpenSubscriptions)
                    ProfileActionRow("▧", "Фото", onOpenPhotos)
                    ProfileActionRow("♫", "Аудио / Музыка", onOpenMusic)
                    ProfileActionRow("⇩", "Кэш аудио") {
                        profileNotice = "Отдельное управление кэшем аудио пока не подключено. Музыкальный раздел открывается через пункт «Аудио / Музыка»."
                    }
                    ProfileActionRow("▣", "Видео", onOpenVideo)
                    ProfileActionRow("▧", "Закладки") {
                        profileNotice = "Отдельный экран VK Закладок пока не подключён. Пункт оставлен видимым как честное ограничение."
                    }
                    ProfileActionRow("↩", "Ответы") {
                        profileNotice = "Отдельный экран ответов пока не подключён."
                    }
                    ProfileActionRow("◷", "История", onOpenStory)
                    ProfileActionRow("◉", "Полный профиль") { showDetails = true }
                }
            }
            }

""" + detail_anchor
replace_once(detail_anchor, profile_rows, "vertical profile list insertion")

replace_once(
    "item { ProfileCover(screenState, onSettingsButtonClicked, onOpenBirthdays, onPhotoClicked, onBack) }",
    """item {
                ProfileCover(
                    state = screenState,
                    onSettingsButtonClicked = onSettingsButtonClicked,
                    onOpenBirthdays = onOpenBirthdays,
                    onOpenTools = onOpenTools,
                    onOpenStory = onOpenStory,
                    onOpenVideo = onOpenVideo,
                    onOpenPrivacy = onOpenPrivacy,
                    onOnlineClick = { showOnlineDialog = true },
                    onShowNotice = { message, openSettings ->
                        profileNotice = message
                        profileNoticeOpenSettings = openSettings
                    },
                    onPhotoClicked = onPhotoClicked,
                    onBack = onBack
                )
            }""",
    "profile cover callback wiring"
)

cover_signature = "private fun ProfileCover(state: ProfileScreenState, onSettingsButtonClicked: () -> Unit, onOpenBirthdays: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {"
if source.count("@Composable\n" + cover_signature) != 1:
    raise RuntimeError("ProfileCover composable anchor not found")
row_helper = """private fun ProfileActionRow(icon: String, title: String, onClick: () -> Unit) {
    Column(Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.fillMaxWidth().height(54.dp).clickable(onClick = onClick)
                .padding(horizontal = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text(icon, color = Pink, fontSize = 20.sp)
            Text(title, color = MainText, fontSize = 14.sp, fontWeight = FontWeight.Medium)
        }
        Box(
            Modifier.fillMaxWidth().padding(start = 46.dp).height(1.dp)
                .background(Color(0x14FFFFFF))
        )
    }
}

"""
extended_signature = """private fun ProfileCover(
    state: ProfileScreenState,
    onSettingsButtonClicked: () -> Unit,
    onOpenBirthdays: () -> Unit,
    onOpenTools: () -> Unit,
    onOpenStory: () -> Unit,
    onOpenVideo: () -> Unit,
    onOpenPrivacy: () -> Unit,
    onOnlineClick: () -> Unit,
    onShowNotice: (String, Boolean) -> Unit,
    onPhotoClicked: (String) -> Unit,
    onBack: () -> Unit
) {"""
source = source.replace(
    "@Composable\n" + cover_signature,
    "@Composable\n" + row_helper + "@Composable\n" + extended_signature,
    1
)

replace_once(
    """                Box {
                    Surface(
                        modifier = Modifier.size(40.dp).clickable { overflowExpanded = !overflowExpanded },""",
    """                Surface(
                    modifier = Modifier.height(40.dp).clickable(onClick = onOnlineClick),
                    shape = CircleShape,
                    color = Color(0xCC1A1020),
                    border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x29FF8CDC)),
                    shadowElevation = 5.dp
                ) {
                    Row(
                        modifier = Modifier.fillMaxHeight().padding(horizontal = 10.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Box(
                            Modifier.size(7.dp).clip(CircleShape).background(
                                if (AppSettings.Activity.sendOnlineStatus) Color(0xFF3DDC84) else MutedText
                            )
                        )
                        Text("Онлайн", color = MainText, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                    }
                }
                Box {
                    Surface(
                        modifier = Modifier.size(40.dp).clickable { overflowExpanded = !overflowExpanded },""",
    "visible online settings entry point"
)

replace_once(
    extended_signature + "\n",
    extended_signature + """
    val uriHandler = LocalUriHandler.current
    val settingsViewModel: SettingsViewModel = koinViewModel()
    val settingsState by settingsViewModel.screenStateFlow.collectAsState()
    var openLinkDialog by remember { mutableStateOf(false) }
    var linkValue by remember { mutableStateOf("") }
    var showBlockWarning by remember { mutableStateOf(false) }

    LaunchedEffect(settingsViewModel) {
        settingsViewModel.screenEffectFlow.collect { effect ->
            if (effect is SettingsEffect.Navigate && effect.intent == SettingsNavigationIntent.LogOut) {
                onBack()
            }
        }
    }
""",
    "profile settings/logout state"
)

menu_start = source.find("                    DropdownMenu(", source.find(extended_signature))
if menu_start < 0:
    raise RuntimeError("Anchored profile DropdownMenu not found")
menu_args_end = source.find(") {", menu_start)
if menu_args_end < 0:
    raise RuntimeError("Profile DropdownMenu content start not found")
open_brace = menu_args_end + 2
depth = 0
close_brace = -1
in_string = False
escaped = False
for index in range(open_brace, len(source)):
    ch = source[index]
    if in_string:
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == '"':
            in_string = False
        continue
    if ch == '"':
        in_string = True
    elif ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            close_brace = index
            break
if close_brace < 0:
    raise RuntimeError("Could not match profile DropdownMenu content block")
menu_body = """
                        listOf(
                            "Ответы" to { onShowNotice("Отдельный экран ответов пока не подключён.", false) },
                            "Дни рождения" to onOpenBirthdays,
                            "Настройки" to onSettingsButtonClicked,
                            "Учётные записи" to {
                                onShowNotice(
                                    "Отдельного экрана переключения аккаунтов пока нет. Сохранённые аккаунты обслуживаются AccountsRepository, OAuth-вход — существующим LoginViewModel. Откройте настройки аккаунта.",
                                    true
                                )
                            },
                            "Игры" to onOpenTools,
                            "История" to onOpenStory,
                            "Открыть ссылку" to { openLinkDialog = true },
                            "Заблокировать" to { showBlockWarning = true },
                            "Выход" to {
                                settingsViewModel.handleIntent(
                                    SettingsIntent.ItemClick(SettingsKeys.KEY_ACCOUNT_LOGOUT)
                                )
                            }
                        ).forEachIndexed { index, item ->
                            DropdownMenuItem(
                                text = {
                                    Text(
                                        item.first,
                                        color = MainText,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                },
                                leadingIcon = {
                                    Text(
                                        listOf("↩", "♧", "⚙", "◉", "♟", "◷", "↗", "⊘", "⇥")[index],
                                        color = Pink,
                                        fontSize = 18.sp
                                    )
                                },
                                onClick = {
                                    overflowExpanded = false
                                    item.second()
                                },
                                modifier = Modifier.height(48.dp),
                                contentPadding = PaddingValues(horizontal = 14.dp)
                            )
                        }
"""
source = source[:open_brace + 1] + menu_body + source[close_brace:]

cover_start = source.find(extended_signature)
if cover_start < 0:
    raise RuntimeError("Extended ProfileCover declaration missing")
depth = 0
close_cover = -1
in_string = False
escaped = False
brace_open = source.find("{", cover_start)
for index in range(brace_open, len(source)):
    ch = source[index]
    if in_string:
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == '"':
            in_string = False
        continue
    if ch == '"':
        in_string = True
    elif ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            close_cover = index
            break
if close_cover < 0:
    raise RuntimeError("Could not locate end of ProfileCover")
dialogs = """
    if (showBlockWarning) {
        AlertDialog(
            onDismissRequest = { showBlockWarning = false },
            title = { Text("Приватность и чёрный список", color = MainText) },
            text = {
                Text(
                    "VK-блокировка пользователя не выполняется. Откроется локальный центр приватности YAGODKA; его настройки не изменяют чёрный список VK.",
                    color = MutedText
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    showBlockWarning = false
                    onOpenPrivacy()
                }) { Text("Открыть приватность", color = Pink) }
            },
            dismissButton = {
                TextButton(onClick = { showBlockWarning = false }) { Text("Отмена", color = MutedText) }
            },
            containerColor = Color(0xF40E0810),
            titleContentColor = MainText,
            textContentColor = MutedText,
            shape = RoundedCornerShape(20.dp)
        )
    }

    if (openLinkDialog) {
        AlertDialog(
            onDismissRequest = { openLinkDialog = false },
            title = { Text("Открыть ссылку", color = MainText) },
            text = {
                OutlinedTextField(
                    value = linkValue,
                    onValueChange = { linkValue = it },
                    singleLine = true,
                    placeholder = { Text("https://example.com", color = MutedText) },
                    shape = RoundedCornerShape(14.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedTextColor = MainText,
                        unfocusedTextColor = MainText,
                        focusedBorderColor = Pink,
                        unfocusedBorderColor = Color(0x29FF8CDC),
                        cursorColor = Pink,
                        focusedContainerColor = Color(0x08FFFFFF),
                        unfocusedContainerColor = Color(0x08FFFFFF)
                    )
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    val uri = Uri.parse(linkValue.trim())
                    if (uri.scheme?.lowercase() in listOf("http", "https") && !uri.host.isNullOrBlank()) {
                        openLinkDialog = false
                        runCatching { uriHandler.openUri(uri.toString()) }
                            .onFailure { onShowNotice("Не удалось открыть эту ссылку.", false) }
                    } else {
                        onShowNotice("Разрешены только корректные ссылки http:// и https://.", false)
                    }
                }) { Text("Открыть", color = Pink) }
            },
            dismissButton = {
                TextButton(onClick = { openLinkDialog = false }) { Text("Отмена", color = MutedText) }
            },
            containerColor = Color(0xF40E0810),
            titleContentColor = MainText,
            textContentColor = MutedText,
            shape = RoundedCornerShape(20.dp)
        )
    }

    if (settingsState.dialog is SettingsDialog.LogOut) {
        AlertDialog(
            onDismissRequest = {
                settingsViewModel.handleIntent(SettingsIntent.Dialog.Dismiss)
            },
            title = { Text("Выйти из аккаунта?", color = MainText) },
            text = { Text("Подтверди выход из текущего VK-аккаунта.", color = MutedText) },
            confirmButton = {
                TextButton(onClick = {
                    settingsViewModel.handleIntent(SettingsIntent.Dialog.ConfirmClick())
                }) { Text("Выйти", color = Pink) }
            },
            dismissButton = {
                TextButton(onClick = {
                    settingsViewModel.handleIntent(SettingsIntent.Dialog.Dismiss)
                }) { Text("Отмена", color = MutedText) }
            },
            containerColor = Color(0xF40E0810),
            titleContentColor = MainText,
            textContentColor = MutedText,
            shape = RoundedCornerShape(20.dp)
        )
    }
"""
source = source[:close_cover] + dialogs + source[close_cover:]

for required in (
    '"Ответы"', '"Дни рождения"', '"Настройки"', '"Учётные записи"', '"Игры"',
    '"История"', '"Открыть ссылку"', '"Заблокировать"', '"Выход"',
    "SettingsDialog.LogOut", "SettingsIntent.Dialog.ConfirmClick()",
    "onOpenPrivacy", "showBlockWarning", "Открыть приватность",
    "if (screenState.isOwnProfile)",
    "uri.scheme?.lowercase() in listOf(\"http\", \"https\")"
):
    if required not in source:
        raise RuntimeError(f"Profile stage-one action missing: {required}")

gradle_path = root / "feature/profile/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if "implementation(projects.feature.settings)" not in gradle:
    anchor = "    implementation(projects.core.datastore)\n"
    if gradle.count(anchor) != 1:
        raise RuntimeError("Profile SettingsViewModel dependency anchor missing")
    gradle_path.write_text(gradle.replace(anchor, anchor + "    implementation(projects.feature.settings)\n", 1), encoding="utf-8")

route_relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
route_path = root / route_relative
route_source = route_path.read_text(encoding="utf-8")
if "onOpenPrivacy: () -> Unit" not in route_source:
    route_anchor = "    onOpenTools: () -> Unit = {},\n"
    if route_source.count(route_anchor) == 1:
        route_source = route_source.replace(
            route_anchor,
            route_anchor + "    onOpenPrivacy: () -> Unit = {},\n",
            1
        )
    else:
        route_anchor = "    onOpenTools: () -> Unit = {}\n"
        if route_source.count(route_anchor) != 1:
            raise RuntimeError("ProfileRoute: cannot insert the local privacy callback parameter")
        route_source = route_source.replace(
            route_anchor,
            "    onOpenTools: () -> Unit = {},\n    onOpenPrivacy: () -> Unit = {}\n",
            1
        )
    route_path.write_text(route_source, encoding="utf-8")
if "onOpenPrivacy: () -> Unit" not in route_source:
    raise RuntimeError("ProfileRoute: local privacy callback parameter is missing")
print("PROFILE_ROUTE_PRIVACY_PARAMETER_OK")

path.write_text(source, encoding="utf-8")
print("YAGODKA profile stage one generated: nine overflow entries, eleven compact profile rows, validated URL opening, real SettingsViewModel logout confirmation.")
