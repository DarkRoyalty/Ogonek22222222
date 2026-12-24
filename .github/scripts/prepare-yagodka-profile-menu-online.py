#!/usr/bin/env python3
"""Add the Kate Lite-style profile menu and connect the existing online preference to OnlineService."""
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


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
replace_once(
    profile,
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.MaterialTheme\nimport androidx.compose.ui.window.Dialog\nimport androidx.compose.ui.window.DialogProperties\nimport androidx.compose.material3.RadioButton\n",
    "profile radio button import",
)
replace_once(
    profile,
    "import dev.meloda.fast.profile.model.ProfileScreenState\n",
    "import dev.meloda.fast.profile.model.ProfileScreenState\nimport dev.meloda.fast.datastore.AppSettings\n",
    "profile AppSettings import",
)
replace_once(
    profile,
    "import dev.meloda.fast.datastore.AppSettings\n",
    "import dev.meloda.fast.datastore.AppSettings\nimport dev.meloda.fast.datastore.UserSettings\n",
    "profile UserSettings import",
)
replace_once(
    profile,
    "    val newsfeedService = koinInject<NewsfeedService>()\n",
    "    val newsfeedService = koinInject<NewsfeedService>()\n    val userSettings: UserSettings = koinInject()\n",
    "profile UserSettings injection",
)
replace_once(
    profile,
    "    var showAppInfo by remember { mutableStateOf(false) }\n",
    "    var showProfileMenu by remember { mutableStateOf(false) }\n    var showOnlineDialog by remember { mutableStateOf(false) }\n    var sendOnlineStatus by remember { mutableStateOf(AppSettings.Activity.sendOnlineStatus) }\n",
    "profile menu and online state",
)
replace_once(
    profile,
    '''        if (showAppInfo) {
            AlertDialog(
                onDismissRequest = { showAppInfo = false },
                title = { Text("Информация о приложении", color = MainText) },
                text = {
                    Text(
                        "YAGODKA NEXT\\nСодержимое этого раздела добавим позже.",
                        color = MutedText
                    )
                },
                confirmButton = {
                    TextButton(onClick = { showAppInfo = false }) {
                        Text("Закрыть", color = Pink)
                    }
                },
                containerColor = Color(0xFF1A101E),
                titleContentColor = MainText,
                textContentColor = MutedText
            )
        }
''',
    '''        if (showProfileMenu) {
            Dialog(
                onDismissRequest = { showProfileMenu = false },
                properties = DialogProperties(usePlatformDefaultWidth = false)
            ) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.CenterStart) {
                    Surface(
                        modifier = Modifier.fillMaxHeight().fillMaxWidth(0.86f),
                        shape = RoundedCornerShape(topEnd = 24.dp, bottomEnd = 24.dp),
                        color = Color(0xF40E0810),
                        border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x29FF8CDC))
                    ) {
                        Column(
                            modifier = Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 22.dp),
                            verticalArrangement = Arrangement.spacedBy(9.dp)
                        ) {
                            Box(
                                Modifier.fillMaxWidth().height(2.dp)
                                    .background(Brush.horizontalGradient(listOf(Pink, Purple, Violet)))
                            )
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(11.dp)
                            ) {
                                screenState.avatarUrl?.takeIf { it.isNotBlank() }?.let { avatar ->
                                    AsyncImage(
                                        avatar,
                                        "Аватар профиля",
                                        Modifier.size(48.dp).clip(CircleShape),
                                        contentScale = ContentScale.Crop
                                    )
                                }
                                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                    Text(
                                        screenState.fullName?.takeIf { it.isNotBlank() } ?: "Профиль",
                                        color = MainText,
                                        fontSize = 17.sp,
                                        fontWeight = FontWeight.Bold,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                    screenState.statusText?.takeIf { it.isNotBlank() }?.let {
                                        Text(it, color = MutedText, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                    }
                                }
                                Surface(
                                    modifier = Modifier.size(42.dp).clickable { showProfileMenu = false; showOnlineDialog = true },
                                    shape = CircleShape,
                                    color = Color(0x12FFFFFF),
                                    border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x29FF8CDC)),
                                    shadowElevation = 7.dp
                                ) {
                                    Box(contentAlignment = Alignment.Center) {
                                        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                            Box(
                                                Modifier.size(9.dp).clip(CircleShape)
                                                    .background(if (screenState.online == true) Color(0xFF3DDC84) else Color(0xFF8C8292))
                                            )
                                            Text("Онлайн", color = MutedText, fontSize = 8.sp)
                                        }
                                    }
                                }
                            }
                            Box(Modifier.fillMaxWidth().height(1.dp).background(Color(0x1AFFFFFF)))
                            ProfileMenuRow("♙", "Друзья") { showProfileMenu = false; onOpenFriends() }
                            ProfileMenuRow("▤", "Группы / Сообщества") { showProfileMenu = false; onOpenSubscriptions() }
                            ProfileMenuRow("▧", "Фото") { showProfileMenu = false; onOpenPhotos() }
                            ProfileMenuRow("♫", "Аудио / Музыка") { showProfileMenu = false; onOpenMusic() }
                            ProfileMenuRow("◉", "Полный профиль") { showProfileMenu = false }
                            Spacer(Modifier.weight(1f))
                            Text("YAGODKA NEXT", color = Color(0xFFFF8CDC), fontSize = 11.sp, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
            }
        }
        if (showOnlineDialog) {
            AlertDialog(
                onDismissRequest = { showOnlineDialog = false },
                title = { Text("Онлайн", color = MainText, fontWeight = FontWeight.Bold, fontSize = 16.sp) },
                text = {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        ProfileOnlineOption(
                            selected = sendOnlineStatus,
                            title = "Быть онлайн, когда приложение запущено"
                        ) {
                            sendOnlineStatus = true
                            AppSettings.Activity.sendOnlineStatus = true
                            userSettings.onSendOnlineStatusChanged(true)
                        }
                        ProfileOnlineOption(
                            selected = !sendOnlineStatus,
                            title = "По возможности быть оффлайн"
                        ) {
                            sendOnlineStatus = false
                            AppSettings.Activity.sendOnlineStatus = false
                            userSettings.onSendOnlineStatusChanged(false)
                        }
                        Text(
                            "Настройка прекращает дальнейшую отправку сигналов онлайн. VK может сохранять текущий статус до истечения своего времени активности.",
                            color = MutedText,
                            fontSize = 11.sp
                        )
                    }
                },
                confirmButton = {
                    TextButton(onClick = { showOnlineDialog = false }) {
                        Text("Отмена", color = Pink)
                    }
                },
                containerColor = Color(0xF40E0810),
                titleContentColor = MainText,
                textContentColor = MutedText,
                shape = RoundedCornerShape(20.dp)
            )
        }
''',
    "profile and online dialogs",
)
replace_once(
    profile,
    "item { ProfileCover(screenState, { showAppInfo = true }, onPhotoClicked, onBack) }",
    "item { ProfileCover(screenState, { showProfileMenu = true }, onPhotoClicked, onBack) }",
    "profile cover menu action",
)
replace_once(
    profile,
    '''private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {''',
    '''private fun ProfileOnlineOption(selected: Boolean, title: String, onClick: () -> Unit) {
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(14.dp),
        color = if (selected) Color(0x18FF4DB8) else Color(0x07FFFFFF),
        border = if (selected) {
            androidx.compose.foundation.BorderStroke(1.dp, Brush.linearGradient(listOf(Pink, Purple, Violet)))
        } else {
            androidx.compose.foundation.BorderStroke(1.dp, Color(0x1FFFFFFF))
        },
        shadowElevation = if (selected) 7.dp else 0.dp
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().clickable(onClick = onClick).padding(7.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            RadioButton(
                selected = selected,
                onClick = onClick,
                colors = androidx.compose.material3.RadioButtonDefaults.colors(
                    selectedColor = Pink,
                    unselectedColor = MutedText
                )
            )
            Text(title, color = MainText, fontSize = 14.sp)
        }
    }
}

@Composable
private fun ProfileMenuRow(icon: String, title: String, onClick: () -> Unit) {
    Surface(
        modifier = Modifier.fillMaxWidth().height(52.dp).clickable(onClick = onClick),
        shape = RoundedCornerShape(13.dp),
        color = Color(0x09FFFFFF),
        border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x29FF8CDC))
    ) {
        Row(
            modifier = Modifier.fillMaxSize().padding(horizontal = 13.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text(icon, color = Color(0xFFFF8CDC), fontSize = 22.sp)
            Text(title, color = MainText, fontSize = 14.sp, fontWeight = FontWeight.Medium)
        }
    }
}

private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit) {''',
    "profile menu row component",
)

# The preceding @Composable annotation originally belonged to ProfileCover.
# The inserted menu row becomes a second composable, so restore both annotations
# explicitly and ensure the existing back callback remains in the cover signature.
profile_path = root / profile
profile_source = profile_path.read_text(encoding="utf-8")
menu_signature = "private fun ProfileMenuRow(icon: String, title: String, onClick: () -> Unit) {"
cover_signature = "private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {"
cover_signature_legacy = "private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit) {"
if cover_signature_legacy in profile_source:
    profile_source = profile_source.replace(cover_signature_legacy, cover_signature, 1)
if cover_signature not in profile_source:
    raise RuntimeError("ProfileCover signature with onBack was not generated")
if "@Composable\n" + menu_signature not in profile_source:
    profile_source = profile_source.replace(menu_signature, "@Composable\n" + menu_signature, 1)
if "@Composable\n" + cover_signature not in profile_source:
    profile_source = profile_source.replace(cover_signature, "@Composable\n" + cover_signature, 1)
profile_path.write_text(profile_source, encoding="utf-8")

# The profile feature owns the preference UI, so declare its existing datastore dependency.
replace_once(
    "feature/profile/build.gradle.kts",
    "    implementation(projects.core.domain)\n",
    "    implementation(projects.core.domain)\n    implementation(projects.core.datastore)\n",
    "profile datastore dependency",
)

# Preserve the current app behavior by default, then honor explicit user choice.
replace_once(
    "core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
    "    const val DEFAULT_VALUE_KEY_ACTIVITY_SEND_ONLINE_STATUS = false",
    "    const val DEFAULT_VALUE_KEY_ACTIVITY_SEND_ONLINE_STATUS = true",
    "online preference default",
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/service/OnlineService.kt",
    "import dev.meloda.fast.data.UserConfig\n",
    "import dev.meloda.fast.data.UserConfig\nimport dev.meloda.fast.datastore.AppSettings\n",
    "OnlineService AppSettings import",
)
replace_once(
    "app/src/main/kotlin/dev/meloda/fast/service/OnlineService.kt",
    '''    private fun setOnline() {
        if (onlineJob != null) return
''',
    '''    private fun setOnline() {
        if (!AppSettings.Activity.sendOnlineStatus) {
            logger.debug(this::class, "setOnline(): disabled by user preference")
            return
        }
        if (onlineJob != null) return
''',
    "OnlineService preference guard",
)

replace_once(
    profile,
    '                        ProfileMenuRow("♫", "Аудио / Музыка") { showProfileMenu = false; onOpenMusic() }\n',
    '                        ProfileMenuRow("♫", "Аудио / Музыка") { showProfileMenu = false; onOpenMusic() }\n                        ProfileMenuRow("▣", "Видео") { showProfileMenu = false; onOpenVideo() }\n',
    "local Video Studio menu row",
)

# Extend the existing profile callbacks without adding any VK API method.
profile_screen_path = root / profile
profile_source = profile_screen_path.read_text(encoding="utf-8")
old_route_param = "    onOpenVoice: () -> Unit = {},\n"
if profile_source.count(old_route_param) != 1:
    raise RuntimeError("ProfileRoute: expected one onOpenVoice callback declaration")
profile_source = profile_source.replace(old_route_param, old_route_param + "    onOpenVideo: () -> Unit = {},\n", 1)
old_screen_param = "    onOpenVoice: () -> Unit = {}\n"
if profile_source.count(old_screen_param) != 1:
    raise RuntimeError("ProfileScreen: expected one terminal onOpenVoice callback declaration")
profile_source = profile_source.replace(old_screen_param, "    onOpenVoice: () -> Unit = {},\n    onOpenVideo: () -> Unit = {}\n", 1)
old_profile_call = "ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onBack, onRetry, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenStory, onOpenVoice)"
if profile_source.count(old_profile_call) != 1:
    raise RuntimeError("ProfileScreen: expected one ProfileScreen callback forwarding call")
profile_source = profile_source.replace(old_profile_call, old_profile_call[:-1] + ", onOpenVideo)", 1)
old_route_video_param = "    onOpenVideo: () -> Unit = {},\n"
if profile_source.count(old_route_video_param) != 1:
    raise RuntimeError("ProfileRoute: expected one onOpenVideo callback declaration")
profile_source = profile_source.replace(
    old_route_video_param,
    old_route_video_param + "    onOpenPrivacy: () -> Unit = {},\n",
    1
)
old_screen_video_param = "    onOpenVideo: () -> Unit = {}\n"
if profile_source.count(old_screen_video_param) != 1:
    raise RuntimeError("ProfileScreen: expected one terminal onOpenVideo callback declaration")
profile_source = profile_source.replace(
    old_screen_video_param,
    "    onOpenVideo: () -> Unit = {},\n    onOpenPrivacy: () -> Unit = {}\n",
    1
)
old_profile_call_video = "ProfileScreen(screenState, onSettingsButtonClicked, onPhotoClicked, onMessageClicked, onBack, onRetry, onOpenFriends, onOpenPhotos, onOpenMusic, onOpenSubscriptions, onOpenBirthdays, onOpenTools, onOpenStory, onOpenVoice, onOpenVideo)"
if profile_source.count(old_profile_call_video) != 1:
    raise RuntimeError("ProfileScreen: expected one onOpenVideo callback forwarding call")
profile_source = profile_source.replace(
    old_profile_call_video,
    old_profile_call_video[:-1] + ", onOpenPrivacy)",
    1
)
profile_screen_path.write_text(profile_source, encoding="utf-8")

route = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt"
replace_once(
    route,
    "    onOpenVoice: () -> Unit = {},\n",
    "    onOpenVoice: () -> Unit = {},\n    onOpenVideo: () -> Unit = {},\n",
    "profile navigation video callback",
)
route_path = root / route
route_source = route_path.read_text(encoding="utf-8")
old_voice_forward = "            onOpenVoice = onOpenVoice,\n"
if route_source.count(old_voice_forward) != 2:
    raise RuntimeError("ProfileRoute: expected two onOpenVoice forwarding arguments")
route_source = route_source.replace(
    old_voice_forward,
    old_voice_forward + "            onOpenVideo = onOpenVideo,\n",
    2,
)
route_path.write_text(route_source, encoding="utf-8")

main = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
replace_once(
    main,
    '''                        composable("yagodka_profile_music") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 2)
                        }
''',
    '''                        composable("yagodka_profile_music") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 2)
                        }
                        composable("yagodka_profile_video_studio") {
                            YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = 6)
                        }
''',
    "local Video Studio destination",
)
replace_once(
    main,
    '''                                onOpenPrivacy = { navController.navigate(YagodkaSystems) { launchSingleTop = true } }
''',
    '''                                onOpenPrivacy = { navController.navigate(YagodkaSystems) { launchSingleTop = true } },
                                onOpenVideo = {
                                    navController.navigate("yagodka_profile_video_studio") { launchSingleTop = true }
                                }
''',
    "local Video Studio profile callback",
)

media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
replace_once(
    media,
    "var selectedTab by remember { mutableIntStateOf(if (initialTab in setOf(0, 2, 3)) initialTab else 0) }",
    "var selectedTab by remember { mutableIntStateOf(if (initialTab in setOf(0, 2, 3, 6)) initialTab else 0) }",
    "allow local Video Studio initial tab",
)
replace_once(
    media,
    "ScrollableTabRow(selectedTabIndex = listOf(0, 2, 3).indexOf(selectedTab).coerceAtLeast(0), edgePadding = 12.dp)",
    "ScrollableTabRow(selectedTabIndex = listOf(0, 2, 3, 4, 5, 6, 7).indexOf(selectedTab).coerceAtLeast(0), edgePadding = 12.dp)",
    "local Video Studio tab selection mapping",
)

print("Kate-style YAGODKA profile menu installed with local Video Studio; existing online preference now gates OnlineService.")
