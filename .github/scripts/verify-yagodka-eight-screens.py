#!/usr/bin/env python3
"""Guard the eight approved YAGODKA NEXT reference screens against accidental removal."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

screens = {
    "01 Home": (
        "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt",
        ("YAGODKA NEXT", "ДОБРО ПОЖАЛОВАТЬ", "БЫСТРЫЙ ДОСТУП", "HomeQuickTile", "BorderStroke(", "height(108.dp)", "alpha = 0.24f", "НЕДАВНЯЯ АКТИВНОСТЬ", "mediaItems.firstOrNull()?.previewUrl", "onOpenMessages", "onOpenProfile", "onOpenFeed", "onOpenCommunities", "onOpenMusic", "onOpenMedia", "onOpenServices"),
    ),
    "02 Messages list": (
        "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
        ("searchQuery", "filteredConvos", "pinned", "unread", "ConvosList("),
    ),
    "03 Conversation": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
        ("messageSearchQuery", "filteredUiMessages", "draftRestorePending", "uiMessages = filteredUiMessages", "text = \"♛\"", "🍇", "alpha = 0.045f"),
    ),

    "03a Conversation header glass": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt",
        ("RoundedCornerShape(bottomStart = 22.dp, bottomEnd = 22.dp)", ".clip(headerShape)", "primary.copy(alpha = 0.20f)", "HazeMaterials.thick()"),
    ),

    "03b Conversation composer glass": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt",
        ("alpha = if (theme.darkMode) 0.30f else 0.20f", "alpha = if (theme.darkMode) 0.055f else 0.025f", "shape = inputBarShape", "onActionButtonClicked()", "onAttachmentButtonClicked()"),
    ),
    "03c Neon message bubbles": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt",
        ("width = 0.9.dp", "alpha = if (isOut) 0.28f else if (theme.darkMode) 0.16f else 0.10f", "shape = RoundedCornerShape(", "container = outgoing", "container = incoming"),
    ),
    "04 Profile": (
        "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
        ("fun ProfileRoute(", "fun ProfileScreen(", "screenState.avatarUrl", "screenState.fullName", "Моя страница", "Ягодка NEXT ♡", "ProfileStatCard", "ProfileMenuRow", "Редактировать профиль", "onSettingsButtonClicked", "onPhotoClicked", "Color(0x66FF83B8)", "Color(0x55FF83B8)"),
    ),
    "05 Feed": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("feedRepository.fetchFeed", "fetchSubscriptionsFeed", "feedMode", "Для вас", "Подписки", "feedFilter", "nextFeedCursor", "row.authorAvatarUrl", "row.publishedAt", "Фото публикации", "row.communityId", "Вы администратор", "Вы подписаны · Отписаться", "YagodkaPanel", "Лента"),
    ),
    "06 Voice recorder": (
        "app/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt",
        ("VoiceRecorder", "fun VoiceStudioPanel(onClose: () -> Unit = {})", "Библиотека записей", "Начать запись", "Завершить", "Слушать", "Экспорт"),
    ),
    "07 Settings": (
        "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
        ("SettingsReferencePalette", "settingsSearch", "Поиск настроек", "SettingsNavigationRow", "SettingsSectionCard", "onSettingsItemClicked", "VoiceStudioSettingsCard", "VOICE STUDIO", "Качество Opus", "bitrate_kbps", 'putInt("bitrate_kbps"', "Шумоподавление", "Ограничение пиков"),
    ),
    "08 Communities": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("getCommunities", "getCommunityCatalogInfo", "communityFilter", "Ваши", "Рекомендации", "64.dp", "Рекомендация для вас", "＋  Подписаться", "YagodkaPanel", "Подписаться", "Отписаться", "service.joinCommunity"),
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
        ("localMeta?.alias", "titleMedium.copy(fontWeight = FontWeight.Bold)", "YagodkaPanel(", "PaddingValues(horizontal = 12.dp, vertical = 8.dp)", "RoundedCornerShape(20.dp)"),
    ),
    "12 Chat toolbar": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt",
        ("YagodkaActionChip", "⌕  Поиск", "onSearchClicked"),
    ),
    "13 Navigation drawer": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
        ("ModalNavigationDrawer", "NavigationDrawerItem", "YAGODKA NEXT 2.0", "ТВОЁ ПРОСТРАНСТВО VK", "АККАУНТ", "LocalUser.current?.fullName", "VK ID · $it", "bottomNavigationIndexes"),
    ),
    "14 Systems Hub": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
        ("YagodkaPanel", "Резервное копирование", "Приватность и память", "Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create"),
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
for name, (relative, anchors) in screens.items():
    path = root / relative
    if not path.is_file():
        missing.append(f"{name}: missing source {relative}")
        continue
    source = path.read_text(encoding="utf-8")
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{name}: missing required UI/behavior anchors: {', '.join(absent)}")

# All reference surfaces share the same electric Neon UI palette, including auth and startup.
neon_contract = {
    "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt": (
        "YAGODKA NEXT NEON UI palette", "0xFFF044B8", "0xFFB238F5", "0xFFFF5BBE", "0xFF08050E"
    ),
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt": (
        "YagodkaSplash()", "0xFF08050E", "0xFFB238F5"
    ),
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt": (
        "YagodkaBerryMark(", "0xFFB238F5", "0xFFFF5BBE", "BorderStroke(1.dp, Color(0xCCB84BFF))"
    ),
    "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt": (
        "Подтверждение", "0xFF170B29", "BorderStroke(1.dp, Color(0xCCB84BFF))"
    ),
    "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt": (
        "0xFFB238F5", "YAGODKA NEXT", "HomeQuickTileIcon(marker)", "Canvas(modifier = Modifier.size(28.dp))"
    ),
    "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "Моя страница", "ProfileMenuRow"
    ),
    "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt": (
        "0xFFFF58C7", "Поиск настроек"
    ),
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt": (
        "0xFF6F1F72", "0xFF1B102B", "0xFFE3A6FF"
    ),
}
for relative, anchors in neon_contract.items():
    path = Path(relative) if relative.startswith("features/") else root / relative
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
    for token in ("screenState.userId", "screenState.onlineLabel", "screenState.birthday"):
        if token in profile_source:
            missing.append("Profile: references unavailable ProfileScreenState field " + token)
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
    for marker in ("Voice Studio", "yagodka_voice_studio", 'composable("yagodka_voice_studio")', "YagodkaVoiceStudioScreen(onClose", "isVoiceStudio"):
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

profile_reference = root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
if profile_reference.is_file():
    profile_source = profile_reference.read_text(encoding="utf-8")
    if profile_source.count("model = screenState.avatarUrl") != 1:
        missing.append("04 Profile: avatar must appear once; the cover must use the branded crown-and-strawberry artwork")
    for anchor in ('"♛"', '"🍓"', '"YAGODKA  ♡"'):
        if anchor not in profile_source:
            missing.append("04 Profile: branded cover artwork is incomplete: " + anchor)

if missing:
    raise RuntimeError("YAGODKA reference verification failed:\n- " + "\n- ".join(missing))

print("YAGODKA NEXT purple-pink Neon UI screen and VK service contract passed: auth, startup, Voice Studio, reference screens, shared NewsfeedService, live feed, discovery, media and navigation.")
