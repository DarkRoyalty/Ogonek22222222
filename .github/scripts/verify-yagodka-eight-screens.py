#!/usr/bin/env python3
"""Run source-marker checks for generated UI; this is not visual acceptance."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# This marker suite validates the retired Fast Messenger MainScreen/NavHost
# implementation. Canonical YAGODKA now owns a separate app-level navigation shell;
# Kotlin compilation and dedicated canonical-app checks validate that implementation.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger reference-screen marker suite for canonical YAGODKA.")
    raise SystemExit(0)

screens = {
    "01 Home": (
        "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt",
        ("Ягодка NEXT", "ДОБРО ПОЖАЛОВАТЬ", "accountPhotoUrl", "HomePostCard(post)", "HomePostSkeleton()", "Истории", "Авторы для вас", "Brush.sweepGradient", "BorderStroke(", "onOpenProfile", "onOpenFeed", "onOpenCommunities", "onOpenMusic", "onOpenMedia", "onOpenServices"),
    ),
    "02 Messages list": (
        "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
        ("searchQuery", "filteredConvos", "pinned", "unread", "ConvosList("),
    ),
    "03 Conversation": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
        ("messageSearchQuery", "filteredUiMessages", "visibleSearchResults", "highlightedMessageCmId", "draftRestorePending", "uiMessages = uiMessages", "animateScrollToItem(index + 1)", "text = \"♛\"", "🍇"),
    ),

    "03a Conversation header glass": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt",
        ("RoundedCornerShape(bottomStart = 22.dp, bottomEnd = 22.dp)", ".clip(headerShape)", "HazeMaterials.thick()"),
    ),

    "03b Conversation composer glass": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
        ("shape = inputBarShape", "onActionButtonClicked()", "onAttachmentButtonClicked()"),
    ),
    "03c Neon message bubbles": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt",
        ("width = 0.9.dp", "alpha = if (isOut) 0.28f else if (theme.darkMode) 0.16f else 0.10f", "shape = RoundedCornerShape(", "container = outgoing", "container = incoming"),
    ),
    "04 Profile": (
        "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
        ("fun ProfileRoute(", "fun ProfileScreen(", "state.avatarUrl", "screenState.fullName", "Моя страница", "onSettingsButtonClicked", "onPhotoClicked", "YagodkaPanel("),
    ),
    "05 Feed": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("feedRepository.fetchFeed", "fetchSubscriptionsFeed", "feedMode", "Для вас", "Подписки", "feedFilter", "nextFeedCursor", "row.authorAvatarUrl", "row.publishedAt", "Фото публикации", "row.communityId", "Вы администратор", "Вы подписаны · Отписаться", "YagodkaPanel", "Лента"),
    ),
    "06 Voice recorder": (
        "app/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt",
        ("VoiceRecorder", "fun VoiceStudioPanel(", "Библиотека записей", "Начать запись", "Завершить", "Слушать", "Экспорт"),
    ),
    "07 Settings": (
        "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
        ("SettingsReferencePalette", "settingsSearch", "Поиск настроек", "SettingsNavigationRow", "SettingsSectionCard", "onSettingsItemClicked", "VoiceStudioSettingsCard", "VOICE STUDIO", "Качество Opus", "bitrate_kbps", 'putInt("bitrate_kbps"', "Шумоподавление", "Ограничение пиков"),
    ),
    "08 Communities": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("getCommunities", "getCommunityCatalogInfo", "communityFilter", "Ваши", "Рекомендации", "Рекомендация для вас", "＋  Подписаться", "YagodkaPanel", "Подписаться", "Отписаться", "service.joinCommunity"),
    ),
    "09 Friends": (
        "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt",
        ("Твои люди", "importantFriends", "regularFriends", "YagodkaPanel", "toggleImportant"),
    ),
    "10 Friend row": (
        "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt",
        ("isImportant", "onToggleImportant", "onMessageClicked"),
    ),
    "11 Conversation row": (
        "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt",
        ("localMeta?.alias", "fontSize = 15.sp", "fontSize = 13.sp", "Color(0xFFB8A8C2)", "Brush.linearGradient"),
    ),
    "12 Chat toolbar": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt",
        ("YagodkaActionChip", "⌕  Поиск", "onSearchClicked"),
    ),
    "13 Navigation drawer": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
        ("ModalNavigationDrawer", "NavigationDrawerItem", "Ягодка NEXT · Твоё пространство", "Статус не указан", "DrawerStatistic", "fillMaxWidth(0.85f)", "Настройки Ягодка NEXT", "Музыка", "Видео", "Избранное", "QR-инструменты", "Разделы VK", "bottomNavigationIndexes"),
    ),
    "14 Services": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
        ("GridCells.Fixed(4)", "Меню", "statusBarsPadding()", "LocalUser.current", "Друзья", "Сообщества", "Музыка", "Настройки", "Ещё", 'navigate("yagodka_profile_subscriptions")', "onOpenTools", "onOpenSettings"),
    ),
    "14a Tools Hub": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt",
        ("Резервное копирование", "Приватность и память", "Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "Органайзер бесед"),
    ),
    "15 Media Hub": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
        ("YagodkaPanel", "Фото · ${photos.size}", "↻  Обновить", "refreshKey"),
    ),
    "16 Settings design": (
        "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
        ("SettingsReferencePalette", "settingsSearch", "Поиск настроек", "SettingsNavigationRow", "SettingsSectionCard", "ic_music_note_round_24", "onSettingsItemValueChanged", "getSharedPreferences(\"yagodka_voice_settings\""),
    ),
}

missing = []
main_drawer = (root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt").read_text(encoding="utf-8")
for forbidden in ("Akane" + " VK", 'Text("Медиа"'):
    if forbidden in main_drawer:
        missing.append("Navigation drawer retained removed branding/item: " + forbidden)
for required in ('"yagodka_music"', '"yagodka_video_studio"', '"Настройки Ягодка NEXT"'):
    if required not in main_drawer:
        missing.append("Navigation drawer is missing: " + required)
settings_source = (root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt").read_text(encoding="utf-8")
for required in ("Органайзер бесед", "Приватность", "Хранилище и загрузки", "Резервная копия"):
    if required not in settings_source:
        missing.append("Settings is missing moved item: " + required)
for name, (relative, anchors) in screens.items():
    path = root / relative
    if not path.is_file():
        missing.append(f"{name}: missing source {relative}")
        continue
    source = path.read_text(encoding="utf-8")
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{name}: missing required UI/behavior anchors: {', '.join(absent)}")

# Verify the approved near-black Neon Glass palette, not the retired purple template.
neon_contract = {
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt": (
        "YAGODKA NEXT NEON UI palette", "0xFFB03AE0", "0xFFFF4DB8", "0xFF0E0810"
    ),
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt": (
        "object YagodkaDesignTokens", "object Colors", "object Spacing", "object Radius", "object Motion"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt": (
        "Brush.radialGradient", "0x66BE288C", "0x40FF3CB4"
    ),
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt": (
        "YagodkaBerryMark("
    ),
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt": (
        "Подтверждение"
    ),
    "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt": (
        "fun YagodkaHomeScreen(", "HomeQuickTile"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "YagodkaPanel(", "state.avatarUrl", "screenState.fullName"
    ),
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt": (
        "SettingsReferencePalette", "0xFF0E0810", "0xFFFF4DB8", "SettingsSectionCard"
    ),
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt": (
        "messageBubbleColors", "bubbleBorderColor"
    ),
}
for relative, anchors in neon_contract.items():
    path = root / relative
    if not path.is_file():
        missing.append("Neon UI: missing generated source " + relative)
        continue
    source = path.read_text(encoding="utf-8")
    absent = [item for item in anchors if item not in source]
    if absent:
        missing.append("Neon UI: " + relative + " missing " + ", ".join(absent))

# The profile reference has no VK Video destination; ordinary video attachments remain supported elsewhere.
profile_source_path = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
if profile_source_path.is_file():
    profile_source = profile_source_path.read_text(encoding="utf-8")
    if 'ProfileMenuRow("Видео"' in profile_source or "VK Видео" in profile_source:
        missing.append("Profile: VK Video must not appear in the YAGODKA profile menu")
    state_path = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/model/ProfileScreenState.kt"
    if not state_path.is_file():
        missing.append("Profile: ProfileScreenState source is missing")
    else:
        state_source = state_path.read_text(encoding="utf-8")
        for token in ("userId: Long?", "isOwnProfile: Boolean = true", "birthday: String?", "onlineLabel: String?"):
            if token not in state_source:
                missing.append("Profile: ProfileScreenState is missing supported field " + token)
else:
    missing.append("Profile: generated profile screen is missing")

# Voice Studio must preserve the complete reference composition, not only its title.
voice_path = root / "app/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt"
if voice_path.is_file():
    voice_source = voice_path.read_text(encoding="utf-8")
    voice_contract = (
        'VoiceTab("Запись"', 'VoiceTab("Библиотека"', 'VoiceTab("Обработка"',
        "LevelBars(", "WaveformTimeline(", "Библиотека записей", "Импорт OGG",
        "trimStart", "trimEnd", "Экспорт", "Начать запись", "Завершить",
    )
    absent = [item for item in voice_contract if item not in voice_source]
    if absent:
        missing.append("Voice Studio: incomplete reference controls: " + ", ".join(absent))
else:
    missing.append("Voice Studio: source panel is missing")

# Voice capture preferences are managed in Settings, independently from the deferred Studio module.
voice_settings = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
if voice_settings.is_file():
    settings_source = voice_settings.read_text(encoding="utf-8")
    settings_contract = (
        "VOICE STUDIO", "Original", "Clean", "Studio", "Качество Opus", "bitrate_kbps", "Шумоподавление",
        "Эхоподавление", "Автоматическое усиление", "Фильтрация речи",
        "Компрессия", "Ограничение пиков", 'getSharedPreferences("yagodka_voice_settings"',
        'putString("profile"', 'putBoolean("noise_suppression"', 'putBoolean("echo_cancellation"',
        'putBoolean("auto_gain"', 'putBoolean("speech_filter"', 'putBoolean("compression"',
        'putBoolean("peak_limiter"',
    )
    absent = [item for item in settings_contract if item not in settings_source]
    if absent:
        missing.append("Voice Studio Settings: missing controls or persistence: " + ", ".join(absent))
else:
    missing.append("Voice Studio Settings: SettingsScreen source is missing")

# The recording screen must not duplicate capture settings.
if voice_path.is_file() and ("Настройки записи" in voice_source or "showSettingsDialog" in voice_source):
    missing.append("Voice Studio: capture settings still appear inside the recorder panel")

# Chat attachments must expose all three pickers and route them through VK upload/save.
attachment_route = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt"
attachment_vm = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
if not attachment_route.is_file() or not attachment_vm.is_file():
    missing.append("Chat attachments: route or view-model source is missing")
else:
    route_source = attachment_route.read_text(encoding="utf-8")
    vm_source = attachment_vm.read_text(encoding="utf-8")
    for item in ("photoPicker", "videoPicker", "documentPicker", "photoPicker.launch", "videoPicker.launch", "documentPicker.launch"):
        if item not in route_source:
            missing.append("Chat attachments: missing picker hook " + item)
    for item in ("uploadAndSendAttachment", "uploadAndSendVideo", "photosRepository.saveMessagePhoto", "videosRepository.upload", "filesRepository.saveMessageFile", "MAX_ATTACHMENT_BYTES"):
        if item not in vm_source:
            missing.append("Chat attachments: missing VK upload flow " + item)

# The navigation drawer must expose every existing destination and live account identity.
drawer_generator = root.parent.parent / ".github/scripts/prepare-yagodka-navigation-drawer.py"
if drawer_generator.is_file():
    drawer_source = drawer_generator.read_text(encoding="utf-8")
    for route in ("YagodkaHome", "ConvoGraph", "YagodkaDiscoveryHub", "Friends", "Profile", "YagodkaMediaHub", "YagodkaSystems"):
        if route not in drawer_source:
            missing.append("Navigation drawer: missing destination " + route)
    for marker in ("Voice Studio", "yagodka_voice_studio", 'composable("yagodka_voice_studio")', "YagodkaVoiceStudioScreen(", "isVoiceStudio"):
        if marker not in drawer_source:
            missing.append("Navigation drawer: Voice Studio quick access missing " + marker)
    if "LocalUser.current?.fullName" not in drawer_source or "LocalUser.current?.id" not in drawer_source:
        missing.append("Navigation drawer: VK account identity is not shown")
    if "if (index !in bottomNavigationIndexes)" in drawer_source:
        missing.append("Navigation drawer: primary destinations are hidden from the menu")
else:
    missing.append("Navigation drawer: generator script not found")

# All VK discovery and media operations must share the authenticated Retrofit service.
service_path = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt"
if not service_path.is_file():
    missing.append("VK integration: shared NewsfeedService was not generated")
else:
    service_source = service_path.read_text(encoding="utf-8")
    required_api_methods = (
        "getNewsfeed", "getStories", "getNotifications", "getMyPhotos",
        "getCommunities", "searchPeople", "searchCommunities",
        "getCommunityById", "joinCommunity", "leaveCommunity",
        "searchPosts", "searchMessages", "searchPhotos",
        "addLike", "deleteLike", "getFriendSuggestions", "addFriend",
    )
    absent = [method for method in required_api_methods if f"suspend fun {method}(" not in service_source]
    if absent:
        missing.append("VK integration: NewsfeedService missing methods: " + ", ".join(absent))

network_module = root / "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
if network_module.is_file():
    network_source = network_module.read_text(encoding="utf-8")
    if "YagodkaDiscoveryService" in network_source:
        missing.append("VK integration: NetworkModule still registers a parallel discovery service")
    if network_source.count("service(NewsfeedService::class.java)") != 1:
        missing.append("VK integration: NewsfeedService must have exactly one Koin registration")
legacy_service = root / "core/network/src/main/kotlin/dev/meloda/fast/network/service/yagodka/YagodkaDiscoveryService.kt"
if legacy_service.exists():
    missing.append("VK integration: obsolete YagodkaDiscoveryService source still exists")

discovery_screen = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
if discovery_screen.is_file():
    source = discovery_screen.read_text(encoding="utf-8")
    if "YagodkaDiscoveryService" in source:
        missing.append("VK integration: discovery screen still uses a parallel service")
feed_repository = root / "core/data/src/main/kotlin/dev/meloda/fast/data/api/yagodka/YagodkaFeedRepository.kt"
if feed_repository.is_file():
    source = feed_repository.read_text(encoding="utf-8")
    if "YagodkaDiscoveryService" in source or "service.getFeed(" in source:
        missing.append("VK integration: feed repository is not using NewsfeedService.getNewsfeed")
    if "fetchSubscriptionsFeed" not in source or "service.getFriends(" not in source:
        missing.append("VK integration: subscriptions feed must combine friends and communities through NewsfeedService")

# Profile branding is validated above; do not require retired crown/strawberry artwork.

if missing:
    raise RuntimeError("YAGODKA reference verification failed:\n- " + "\n- ".join(missing))

print("Marker checks passed; this is not visual acceptance. The APK must be checked by the user on-device.")
