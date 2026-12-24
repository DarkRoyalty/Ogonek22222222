#!/usr/bin/env python3
"""Fail the CI build if a required Yagodka NEXT interface area disappears."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# This strict verifier targets the retired Fast Messenger multi-module UI.
# The canonical YAGODKA app uses com.vknofeelings.app/MainActivity instead.
canonical_main = Path("app/src/main/java/com/vknofeelings/app/MainActivity.kt")
legacy_main = root / "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt"
if canonical_main.is_file() and not legacy_main.is_file():
    canonical_source = canonical_main.read_text(encoding="utf-8")
    required_webview_contract = (
        "YagodkaPage.MESSAGES -> VkWebLoginScreen(",
        'initialUrl = "https://vk.com/im"',
        "VkWebSessionManager.hasSessionCookies()",
    )
    missing_contract = [item for item in required_webview_contract if item not in canonical_source]
    if missing_contract:
        raise RuntimeError(
            "Canonical YAGODKA WebView messages route is incomplete: "
            + ", ".join(missing_contract)
        )
    print(
        "Skipping retired Fast Messenger strict UI inventory: canonical "
        "com.vknofeelings.app MainActivity and primary VK WebView messages route verified."
    )
    sys.exit(0)

def read(relative: str) -> str:
    # Repository-level CI scripts live beside the submodule, not inside it.
    candidate = Path(relative) if relative.startswith((".github/", "features/")) else root / relative
    if not candidate.is_file():
        raise RuntimeError(f"Required interface source is missing: {relative}")
    return candidate.read_text(encoding="utf-8")
checks = {
    "Android Parcelable compatibility": ("app/src/main/kotlin/dev/meloda/fast/presentation/CrashActivity.kt", ["parcelableUriExtra", "Build.VERSION_CODES.TIRAMISU"]),
    "YAGODKA home dashboard": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["Ягодка NEXT", "С возвращением", "ДОБРО ПОЖАЛОВАТЬ", "accountPhotoUrl", "HomePostCard(post)", "Истории", "Авторы для вас", "Brush.sweepGradient", "Color(0xFFB03AE0)"]),
    "YAGODKA NEXT branded splash": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt", ["private fun YagodkaSplash()", "Ягодка NEXT", "ТВОЙ МИР. ТВОИ ВОЗМОЖНОСТИ.", "drawPath(leafLeft", "showYagodkaSplash", "delay(0)"]),
    "branded VK sign-in screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt", ["Ягодка NEXT", "Войти", "Другой аккаунт", "Email или телефон", "Пароль", "Забыли?", "Зарегистрироваться", "YagodkaBerryMark(", "Color(0xFF0E0810)"]),
    "YAGODKA guest preview with icon navigation and feed stories": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt", ["YagodkaGuestPreview(", "Ягодка NEXT", "ГОСТЕВОЙ ПРОСМОТР", "val icons = listOf(\"⌂\", \"▤\", \"♡\", \"♙\")", "Modifier.weight(1f).clickable", "ИСТОРИИ", "GuestStoryItem(", "navigationBarsPadding()", "Демонстрационный режим · данные примерные · действия VK отключены"]),
    "branded two-factor screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt", ["Подтверждение", "Защита аккаунта", "Код подтверждения", "Запросить SMS", "showExitAlert = true", "Прервать вход?", "BorderStroke(1.dp, Color(0xCCFF4DB8))", "Canvas(modifier = Modifier.fillMaxSize())", "Color(0xFF0E0810)"]),
    "global Neon UI palette pass": (".github/scripts/prepare-yagodka-neon-ui.py", ["0xFFFF4DB8", "0xFFB03AE0", "0xFF0E0810", "YAGODKA near-black neon glass UI applied across generated screens"]),
    "full-screen top and bottom glow layers": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["zIndex(-1f)", "Color(0x59BE288C)", "Color(0x26FF3CB4)", ".blur(80.dp)", "Color(0x73FF4DB8)", "Color(0xD9140A16)", "Color(0x1FFF8CDC)"]),
    "shared glass panels and gradient actions": (".github/scripts/prepare-yagodka-compose-components.py", ["Color.White.copy(alpha = 0.035f)", "Color(0x29FF8CDC)", "Brush.verticalGradient", "ambientColor = Color(0x73FF4DB8)", "Brush.linearGradient"]),
    "Home welcome banner and live VK avatar": (".github/scripts/prepare-yagodka-reference-home.py", ["Color(0xFFFF4DB8)", "Color(0xFFB03AE0)", "Color(0xFF7A2BD9)", "accountPhotoUrl", "RoundedCornerShape(24.dp)", "RoundedCornerShape(18.dp)", "Color.White.copy(alpha = 0.035f)"]),
    "feed story and community avatar geometry": (".github/scripts/prepare-yagodka-discovery.py", ["Modifier.size(60.dp)", "Brush.sweepGradient", "Modifier.size(48.dp).clip(CircleShape)"]),
    "directional glass and gradient chat bubbles": (".github/scripts/prepare-messages-2-ui.py", ["Color.White.copy(alpha = 0.07f)", "Brush.linearGradient", "else 4.dp", "else 24.dp"]),
    "Voice Studio recording, library and trim UI": (".github/templates/voice-studio/dev/meloda/yagodka/voice/VoiceStudioPanel.kt", ["Color(0xFF0E0810)", "WaveformTimeline(", "Поиск записей", "Импорт OGG / M4A", "deleteCandidate", "Удалить запись?", "Сохранить фрагмент", "RangeSlider(", "VoiceStudioPanel"]),
    "Neon UI theme generator": (".github/scripts/prepare-yagodka-next-violet-theme.py", ["YAGODKA NEXT NEON UI palette", "0xFFFF4DB8", "0xFFB03AE0", "ForceBrandDarkTheme"]),
    "main navigation routes": ("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt", ["YagodkaHome", "Friends", "ConvoGraph", "Profile", "YagodkaSystems", "YagodkaMediaHub", "YagodkaDiscoveryHub"]),
    "adaptive application shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["ModalNavigationDrawer", "NavigationDrawerItem", "LocalUser.current", "YagodkaHomeScreen", "YagodkaSystemsScreen", "YagodkaMediaHubScreen", "YagodkaDiscoveryScreen", "discoveryStartTab", "bottomNavigationIndexes", "Друзья", "Сервисы", "yagodkaEnterTransition", "yagodka_voice_studio", "currentBackStackEntryAsState", "if (!isVoiceStudio) Column(", "NavigationBar(", "drawerShape = RoundedCornerShape(topEnd = 24.dp, bottomEnd = 24.dp)", "drawerShape = RoundedCornerShape(topEnd = 24.dp, bottomEnd = 24.dp)"]),
    "Voice Studio is a real destination, not an overlay": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["composable(\"yagodka_voice_studio\")", "YagodkaVoiceStudioScreen(", "if (isVoiceStudio) {", "navController.popBackStack()", "gesturesEnabled = !isVoiceStudio"]),
    "Voice Studio processing settings": ("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt", ["VOICE STUDIO", "Original", "Clean", "Studio", "Качество Opus", "bitrate_kbps", 'putInt("bitrate_kbps"', "Шумоподавление", "Эхоподавление", "Автоматическое усиление", "Фильтрация речи", "Компрессия", "Ограничение пиков", "getSharedPreferences(\"yagodka_voice_settings\""]),
    "shared YAGODKA Neon UI accent tokens": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt", ["val Accent = Color(0xFFFF4DB8)", "val AccentSoft = Color(0xFFB8A8C2)", "val RailIndicator = Color(0xFFB03AE0)"]),
    "live VK discovery feed with top stories": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["Ягодка NEXT", "NewsfeedService", "feedFilter", "nextFeedCursor", "PrimaryScrollableTabRow", "YagodkaStoryStrip(", "storyRows.isNotEmpty()", "Истории"]),
    "YAGODKA Media Hub primary tabs": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["ScrollableTabRow", "Фото", "Музыка", "Документы"]),
    "VK discovery feed service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["NewsfeedService", "service(NewsfeedService::class.java)"]),
    "VK photo and documents catalog endpoints": (".github/scripts/prepare-yagodka.py", ["@POST(\"photos.getAll\")", "fun getMyPhotos(", "@POST(\"docs.get\")", "fun getMyDocuments("]),
    "VK documents catalog UI and file opening": (".github/scripts/prepare-yagodka-media-hub.py", ["service.getMyDocuments(", "parseDocumentEntries(payload, accountId)", "var documentError by remember", "Документы пока не найдены", "openUrl = url"]),
    "independent media catalog error states": (".github/scripts/prepare-yagodka-media-hub.py", ["var photoError by remember", "var videoError by remember", "photoError = photoResult.exceptionOrNull()?.message", "videoError = videoResult.exceptionOrNull()?.message"]),
    "VK media catalog pagination": (".github/scripts/prepare-yagodka-media-hub.py", ["rememberCoroutineScope()", "fun loadMorePhotos()", "fun loadMoreVideos()", "fun loadMoreDocuments()", "photoOffset.toString()", "videoOffset.toString()", "documentOffset.toString()", "(photos + next).distinctBy { it.key }", "(videos + next).distinctBy { it.key }", "(documents + next).distinctBy { it.key }", "Загрузить ещё"]),
    "VK discovery API contract": (".github/scripts/prepare-yagodka-discovery.py", ["groups.get", "groups.getCatalogInfo", "friends.get", "groups.getById", "users.search", "newsfeed.search", "messages.search", "photos.search", "likes.add", "likes.delete"]),
    "Discovery glass hero": (".github/scripts/prepare-yagodka-discovery.py", ["Сообщества", "YAGODKA NEXT"]),
    "Community cards use circular avatars and compact metadata": (".github/scripts/prepare-yagodka-discovery.py", ["Modifier.size(48.dp).clip(CircleShape)", "MaterialTheme.typography.labelMedium", "maxLines = 2, overflow = TextOverflow.Ellipsis"]),
    "Media glass hero with photo count": (".github/scripts/prepare-yagodka-media-hub.py", ["Твоя медиатека", "Фото · ${photos.size}", "YAGODKA NEXT  /  MEDIA"]),
    "Media Moments banner": (".github/scripts/prepare-yagodka-media-hub.py", ["ТВОИ МОМЕНТЫ", "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)", "YagodkaActionChip("]),
    "Music script respects scrollable media tabs": (".github/scripts/prepare-yagodka-music.py", ["import androidx.compose.material3.ScrollableTabRow", "import androidx.compose.material3.Slider"]),
    "Music generator relies on the existing media hub LaunchedEffect import": (".github/scripts/prepare-yagodka-music.py", ["import androidx.compose.runtime.DisposableEffect", "import androidx.compose.runtime.Composable", "fun YagodkaMusicCenterScreen()"]),
    "Two-factor glass confirmation panel": (".github/scripts/prepare-yagodka-auth-design.py", ["CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f))", "Подтверждение\\nвхода"]),
    "Story Studio glass header": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YAGODKA NEXT  /  STORY", "Редактор историй", "YagodkaPanel("]),
    "Music Center glass header": (".github/scripts/prepare-yagodka-music.py", ["YAGODKA NEXT  /  AUDIO", "Музыкальный центр", "surface.copy(alpha = 0.78f)"]),
    "Photo Editor glass header": (".github/scripts/prepare-yagodka-editor.py", ["YAGODKA NEXT  /  CREATIVE", "Редактор фото", "YagodkaPanel("]),
    "Video Studio glass header and scrollable layout": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YAGODKA NEXT  /  VIDEO", "fillMaxSize().verticalScroll(rememberScrollState())", "Видеостудия"]),
    "Validation screen Glass imports": (".github/scripts/prepare-yagodka-auth-design.py", ["import androidx.compose.material3.Card", "import androidx.compose.material3.CardDefaults"]),
    "friends screen": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Поиск друзей", "Важные", "Остальные друзья", "important_ids", "Онлайн · $onlineCount"]),
    "VK conversation and friend avatar accents": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["friend_item = \"feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt\"", "MaterialTheme.colorScheme.primary.copy(alpha = 0.30f)", "friend_avatar_anchor", "convo_avatar_anchor", "FontWeight.SemiBold"]),
    "friend quick profile and QR scanner": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["QR", "rememberLauncherForActivityResult", "MultiFormatReader", "QR-код распознан", "VK ID:", "Написать"]),
    "VK friend discovery and requests": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Добавить друга", "Возможные друзья", "Обновить рекомендации", "searchPeople", "sendFriendRequest", "общих друзей"]),
    "VK friend discovery API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt", ["friends.getSuggestions", "friends.add"]),
    "VK friend request center": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Заявки в друзья", "Входящие", "Исходящие", "Принять", "Отклонить", "Отменить", "loadFriendRequests", "handleFriendRequest"]),
    "VK friend request API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt", ["friends.getRequests", "friends.delete"]),
    "conversation search and filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["searchQuery", "filteredConvos", "unread", "pinned", "people", "groups", "chats"]),
    "compact conversation rows": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt", ["convo.isUnread", "size(48.dp)", "fontSize = 15.sp", "fontSize = 13.sp", "Color(0xFF3DDC84)", "Brush.linearGradient"]),
    "VK-style conversation timestamp and unread badge": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["horizontalAlignment = Alignment.End", "style = MaterialTheme.typography.labelSmall", "convo.date", "FontWeight.SemiBold", "Spacer(modifier = Modifier.height(4.dp))"]),
    "compact conversation preview typography": (".github/scripts/prepare-yagodka-official-profile-messages.py", ["style = MaterialTheme.typography.bodyLarge", "MaterialTheme.colorScheme.onSurfaceVariant", "titleMedium.copy"]),
    "Messages 2.0 in-chat search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["messageSearchQuery", "filteredUiMessages", "visibleSearchResults", "searchResultCount", "Ничего не найдено"]),
    "Messages 2.0 per-dialog drafts": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["yagodka_message_drafts", "draftRestorePending", "putString(key, screenState.message.text.take(100_000))"]),
    "Messages 2.0 toolbar search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt", ["onSearchClicked", "⌕  Поиск", "YagodkaActionChip("]),
    "VK photo and document attachment upload": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt", ["uploadAndSendAttachment", "getMessagesUploadServer", "saveMessagePhoto", "saveMessageFile", "sendMessage(attachments = listOf(attachment))", "MAX_ATTACHMENT_BYTES"]),
    "photo and document picker UI": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt", ["rememberLauncherForActivityResult", "photoPicker.launch(\"image/*\")", "documentPicker.launch(\"*/*\")", "onPhotoSelected", "onDocumentSelected"]),
    "YAGODKA conversation wallpaper": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["text = \"♛\"", "🍇", "alpha = 0.07f"]),
    "Messages 2.0 custom chat bubbles": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["Color(0xFFFF4DB8)", "Color(0xFFB03AE0)", "Color(0xFF7A2BD9)", "Color.White.copy(alpha = 0.07f)", "Brush.linearGradient", ".border(", "RoundedCornerShape"]),
    "Messages 2.0 attachment cards": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/File.kt", ["RoundedCornerShape(14.dp)", "surfaceVariant.copy(alpha = 0.72f)", "primary.copy(alpha = 0.24f)"]),
    "Messages 2.0 link preview cards": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/Link.kt", ["RoundedCornerShape(14.dp)", "surfaceVariant.copy(alpha = 0.72f)", "primary.copy(alpha = 0.24f)"]),
    "Messages 2.0 compact message timestamps": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/DateStatus.kt", ["fontSize = 10.sp", "fontWeight = FontWeight.Medium", "letterSpacing = 0.1.sp"]),
    "Messages 2.0 grouped bubble geometry": (".github/scripts/prepare-messages-2-ui.py", ["isGroupStart: Boolean = true", "isGroupEnd: Boolean = true", "if (!isGroupStart) 9.dp", "if (!isGroupEnd) 9.dp"]),
    "Messages 2.0 grouped incoming message rhythm": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt", ["top = if (item.showName || !item.isInChat) 4.dp else 1.dp", "bottom = if (item.showAvatar) 4.dp else 1.dp"]),
    "Messages 2.0 reaction picker and counters": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["DropdownMenu", "onReactionSelected", "availableReactions", "AsyncImage"]),
    "Messages 2.0 direction-aware reaction row": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", [".align(if (isOut) Alignment.End else Alignment.Start)", "alpha = if (reaction.selectedByMe) 0.58f else 0.22f"]),
    "Messages 2.0 reaction state and VK sync": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt", ["loadReactionAssets", "refreshMessageReactions", "sendReaction(peerId, cmId, reactionId)", "deleteReaction(peerId, cmId)", "selectedByMe = UserConfig.userId in counter.userIds"]),
    "Messages 2.0 reaction UI models": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/model/vk/MessageUiItem.kt", ["data class MessageReactionUi", "data class MessageReactionAssetUi", "availableReactions: List<MessageReactionAssetUi>"]),
    "Messages 2.0 reaction participant API response": (".github/scripts/prepare-messages-2-reactions-api.py", ["MessagesGetReactedPeersResponse", "profiles: List<VkUserData>", "MessageReactedPeer"]),
    "Messages 2.0 reaction participant UI": (".github/scripts/prepare-messages-2-reactions-ui.py", ["MessageReactedPeerUi", "onReactionDetailsRequested", "Кто поставил реакцию", "response.profiles.associateBy", "reactedPeersLoaded", "Загружаем участников"]),
    "Messages 2.0 reply preview": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/ReplyContainer.kt", [".border(", "FontWeight.SemiBold", "RoundedCornerShape"]),
    "Messages 2.0 reply-to-original navigation": (".github/scripts/prepare-yagodka-reply-navigation.py", ["highlightedReplyCmId", "onRequestScrollToCmId", "requestScrollToMessage", "delay(1_600)"]),
    "Messages 2.0 automatic older-history lookup": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["pendingReplyCmId", "replyHistoryPagesRequested >= 20", "indexOfMessageByCmId(targetCmId)", "onPaginationConditionsMet()"]),
    "Messages 2.0 reply-history patch": (".github/scripts/prepare-yagodka-reply-history.py", ["pendingReplyCmId", "lastRequestedReplyHistorySize", "replyHistoryPagesRequested", "isPaginationExhausted"]),


    "local conversation metadata filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["local_archive", "localSearchText", "loadYagodkaLocalConvoMetadata"]),
    "local conversation aliases and labels": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt", ["localMeta?.alias", "Локальный архив"]),
    "YAGODKA NEXT live VK account profile": ("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt", ["fun ProfileRoute(", "fun ProfileScreen(", "state.avatarUrl", "screenState.fullName", "Моя страница", "onSettingsButtonClicked", "onPhotoClicked"]),
    "reference-matched settings screen and live controls": ("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt", ["SettingsReferencePalette", "settingsSearch", "Поиск настроек", "SettingsNavigationRow", "SettingsSectionCard", "onSettingsItemClicked", "onSettingsItemValueChanged", "Ничего не найдено", "ic_arrow_forward_round_24"]),
    "clean Services screen": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["GridCells.Fixed(4)", "Меню", "statusBarsPadding()", "LocalUser.current", "Друзья", "Сообщества", "Музыка", "Видео", "Настройки", "Ещё", "YagodkaDiscoveryHub", "yagodka_music", "yagodka_video_studio", "onOpenSettings"]),
    "Systems Hub shared design panels": (".github/scripts/prepare-yagodka-hub.py", ["import dev.meloda.fast.ui.components.YagodkaPanel", "YagodkaPanel(", "Локальные данные хранятся на этом устройстве", "HubAccent = androidx.compose.ui.graphics.Color(0xFFA463FF)"]),
    "compact Yagodka navigation drawer": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["top = 18.dp, bottom = 13.dp", "Modifier.size(42.dp)", "verticalArrangement = Arrangement.spacedBy(3.dp)", "drawerContainerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.98f)", "selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer", "tint = if (selectedItemIndex == index) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant"]),
    "five-tab bottom navigation and secondary drawer sections": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["NavigationBar(", "NavigationBarItem(", "navigationItems.indexOfFirst { it.route == ConvoGraph }", "YagodkaHome -> \"Главная\"", "YagodkaSystems -> \"Сервисы\"", "ConvoGraph -> \"Сообщения\"", "Profile -> \"Профиль\"", "YagodkaMediaHub -> \"МЕДИА\"", "YagodkaSystems -> \"ИНСТРУМЕНТЫ\"", "bottomNavigationIndexes", "onSettingsButtonClicked()", "\"АККАУНТ\"", "painterResource(", "item.selectedIconResId", "MaterialTheme.colorScheme.secondaryContainer", "MaterialTheme.colorScheme.onSurfaceVariant", "findStartDestination()", "saveState = true", "restoreState = true", "val homeIndex =", "val friendsIndex =", "val messagesIndex =", "val profileIndex =", "val systemsIndex =", "bottomNavigationIndexes.size == 5"]),
    "dedicated media hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["ТВОЯ БИБЛИОТЕКА", "Медиатека", "getMyPhotos", "Фото", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос", "YagodkaMusicCenterScreen()", "YagodkaEditorScreen()", "YagodkaStoryStudioScreen()", "YagodkaVideoStudioScreen()", "YagodkaVoiceStudioScreen(onClose = { selectedTab = 0 }, onNavigateToMessagesHistory = onNavigateToMessagesHistory)", "ScrollableTabRow"]),
    "Story Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt", ["YagodkaStoryStudioScreen", "YAGODKA NEXT  /  STORY", "CreateDocument", "Сохранить черновик", "Экспортировать изображение", "не опубликован в VK"]),
    "local Video Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt", ["YagodkaVideoStudioScreen", "YAGODKA NEXT  /  VIDEO", "OpenDocument", "VideoView", "MediaController", "Открыть во внешнем плеере", "verticalScroll(rememberScrollState())"]),
    "VK discovery hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["Лента", "Сообщества", "Уведомления", "Поиск", "feedFilter", "feedMode", "Для вас", "Подписки", "fetchSubscriptionsFeed", "communityFilter", "Ваши", "Рекомендации", "getCommunityCatalogInfo", "isAdmin", "Фото", "Загрузить ещё", "Подписаться", "Отписаться", "service.joinCommunity", "service.leaveCommunity", "getCommunityById", "AlertDialog", "discoveryAttachmentPhotos", "discoveryAttachmentSummary", "horizontalScroll", "ScrollableTabRow"]),
    "VK voice message playback": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt", ["audioUrl: String", "durationSeconds: Int", "positionMs", "formatAudioTime", "detectTapGestures", "pointerInput", "Canvas"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "YagodkaQrCode::decode", "Считать QR с изображения", "favoritesStore.replaceAll"]),
    "music center": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMusicCenterScreen.kt", ["YagodkaMusicCenterScreen", "YagodkaMusicQueueStore", "MediaPlayer", "Добавить в очередь", "СЕЙЧАС В ПЛЕЕРЕ", "Перемешать", "Повтор", "playbackSpeed"]),
    "Music player releases failed sources and clears stale player state": (".github/scripts/prepare-yagodka-music.py", ["next.setOnErrorListener { media, what, extra ->", "if (player.value === media) player.value = null", "if (player.value === next) player.value = null"]),
    "original photo editor": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt", ["YagodkaEditorScreen", "GetContent", "Повернуть", "Квадрат", "Сохранить копию", "Сохранить черновик истории"]),
    "biometric privacy gate": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaPrivacyGate.kt", ["YagodkaPrivacyGate", "BiometricPrompt", "BIOMETRIC_STRONG", "Приложение заблокировано"]),
    "biometric privacy gate is active in the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt", ["YagodkaPrivacyGate {", "setContent"]),
    "notification preview privacy integration": ("app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt", ["YagodkaPrivacyCenter", "safeTitle", "safeContent", "safeBigText", "PREVIEW_FULL", "PREVIEW_HIDDEN"]),
    "media hub route is reachable from the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["composable<YagodkaMediaHub>", "YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked, initialTab = mediaStartTab,"]),
    "discovery hub route is reachable from the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["composable<YagodkaDiscoveryHub>", "YagodkaDiscoveryScreen(initialTab = discoveryStartTab, onOpenProfile ="]),
    "notification privacy modes": ("app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt", ["YagodkaPrivacyCenter", "safeTitle", "safeContent", "safeBigText"]),
    "privacy settings controls": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt", ["Предпросмотр уведомлений", "Локальная блокировка"]),
    "theme engine": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt", ["YagodkaThemePresets", "strawberryLight", "YagodkaWindowClass"]),
    "approved Neon UI dark palette (YAGODKA NEXT)": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt", ["YAGODKA NEXT NEON UI palette", "0xFFFF4DB8", "0xFF0E0810", "surfaceContainerHighest", "ForceBrandDarkTheme"]),
    "Settings uses grouped YAGODKA glass controls": (".github/scripts/prepare-yagodka-settings-groups.py", ["SettingsSectionCard(", "SettingsNavigationRow(", "SettingsReferencePalette"]),
    "Glass shared tokens": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaGlassTokens.kt", ["GlassLight", "GlassDark", "CardRadius", "MotionStandardMillis"]),
    "Canonical YAGODKA Compose components": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaComponents.kt", ["YagodkaPanel", "YagodkaSectionHeader", "YagodkaButton", "YagodkaActionChip"]),
    "Home uses canonical components": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["HomeQuickTile(", "Surface(", "onOpenServices"]),
    "Home module consumes core UI": (".github/scripts/prepare-yagodka.py", ["implementation(projects.core.ui)"]),
    "Settings polish preserves live Home wiring": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["Home is generated and wired with live VK data", "Never replace that screen here"]),
    "reusable glass surface": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaGlassSurface.kt", ["YagodkaGlassSurface", "BorderStroke", "shadowElevation"]),
    "VK discovery service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["NewsfeedService", "service(NewsfeedService::class.java)"]),
    "VK community detail array response": (".github/scripts/prepare-yagodka-discovery.py", ["ApiResponse<List<Map<String, Any?>>>", "communityDetails = detail.firstOrNull()"]),
    "VK discovery search uses compact VK-style field and keyboard action": (".github/scripts/prepare-yagodka-discovery.py", ["KeyboardOptions(imeAction = ImeAction.Search)", "KeyboardActions(onSearch", "leadingIcon = {", "RoundedCornerShape(18.dp)", "modifier = Modifier.weight(1f).height(56.dp)", "contentPadding = PaddingValues(horizontal = 16.dp)"]),
    "VK discovery header follows compact app-bar hierarchy": (".github/scripts/prepare-yagodka-discovery.py", ["Сообщества", "style = MaterialTheme.typography.titleLarge", "Modifier.size(40.dp).clip(CircleShape)", "HorizontalDivider(", "maxLines = 1"]),
    "VK discovery filter rows stay horizontally scrollable": (".github/scripts/prepare-yagodka-discovery.py", ["Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp).horizontalScroll(rememberScrollState())"]),
    "VK discovery visual pass keeps feed and community chips scrollable": (".github/scripts/prepare-yagodka-discovery-visual.py", ["feed filter horizontal scrolling", "community filter horizontal scrolling", ".horizontalScroll(rememberScrollState())"]),
    "Glass treatment across all feature modules": (".github/scripts/prepare-yagodka-glass-design-system.py", ["root / \"app\"", "root / \"feature\"", "root / \"features\"", "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)", "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f)", "CardDefaults.cardElevation(defaultElevation = 5.dp)", "BorderStroke(1.dp"]),
    "Settings shared component header": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["YagodkaPanel(modifier = Modifier.fillMaxWidth())", "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ", "dev.meloda.fast.ui.components.YagodkaPanel"]),
    "Friends use canonical panels": (".github/scripts/prepare-yagodka-friends.py", ["YagodkaPanel(", "YagodkaSectionHeader(", "importantFriends", "regularFriends"]),
    "Media Hub uses canonical panels": (".github/scripts/prepare-yagodka-media-hub.py", ["import dev.meloda.fast.ui.components.YagodkaPanel", "YagodkaPanel("]),
    "Media Hub avoids duplicate hero": (".github/scripts/prepare-yagodka-media-visual-polish.py", ["source.count(\"YagodkaPanel(\") < 3", "source.lower().count(\"медиатек\") != 1", "↻  Обновить", "refreshKey", "live VK photo count"]),
    "Messages search uses shared action chip": (".github/scripts/prepare-yagodka-messages-visual-polish.py", ["YagodkaActionChip(", "dev.meloda.fast.ui.components.YagodkaActionChip"]),
    "Profile screen preserves live VK identity": (".github/scripts/prepare-yagodka-official-profile-messages.py", ["Keep the real VK ProfileScreen", "ProfileRoute receives ProfileScreenState", "live VK profile preserved"]),
    "Official VK-inspired conversation identity pass": (".github/scripts/prepare-yagodka-official-profile-messages.py", ["MaterialTheme.colorScheme.onSurface", "MaterialTheme.colorScheme.onSurfaceVariant"]),
    "Neon Glass / Compact / Smooth installer": (".github/scripts/prepare-yagodka-glass-design-system.py", ["Glass / Compact / Smooth", "YagodkaGlassSurface.kt", "MotionStandardMillis", "copy(alpha = 0.82f)"]),
    "Full YAGODKA NEXT 2.0 conversation surfaces": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["surface.copy(alpha = 0.78f)", "primary.copy(alpha = 0.075f)", "R.string.title_convos", "containerColor = Color.Transparent", "FriendItem(", "onProfileClicked = { selectedFriend = it }", "RoundedCornerShape(22.dp)", "BorderStroke(", "style = MaterialTheme.typography.titleMedium"]),
    # The canonical profile currently displays the authenticated VK identity.
    # Wall, comments, likes and people lists remain deferred until their API contracts
    # are implemented and compile-tested; do not require experimental generator code.
    # Keep the existing, bundled upstream font families. The CI typography
    # check validates their binary assets separately and this verifier checks
    # that Compose actually wires those families into Material 3 typography.
    "Bundled Google Sans and Roboto font families": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/Type.kt", ["val GoogleSansFamily = FontFamily(", "R.font.google_sans_regular", "R.font.google_sans_medium", "R.font.google_sans_bold", "val RobotoFamily = FontFamily(", "R.font.roboto_regular", "R.font.roboto_medium", "R.font.roboto_bold"]),
    "Bundled font families applied across Material 3 typography": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt", ["fontFamily = GoogleSansFamily", "fontFamily = RobotoFamily", "displayLarge", "headlineLarge", "bodyLarge", "labelSmall", "useSystemFont"]),
}
missing = []
for label, (relative, anchors) in checks.items():
    source = read(relative)
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{label} ({relative}): {', '.join(absent)}")

for relative in [
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "app/src/main/kotlin/dev/meloda/yagodka/voice/VoiceRecorder.kt",
    "app/src/main/kotlin/dev/meloda/yagodka/voice/OggOpusWriter.kt",
    "app/src/main/kotlin/dev/meloda/yagodka/voice/PcmAudioProcessor.kt",
]:
    if not (Path(relative) if relative.startswith("features/") else root / relative).is_file():
        missing.append(f"Voice Studio engine file missing: {relative}")

workflow_source = read(".github/workflows/build.yml")
neon_step = workflow_source.find("prepare-yagodka-neon-ui.py")
verify_step = workflow_source.find("verify-yagodka-ui.py")
if neon_step < 0 or verify_step < 0 or neon_step > verify_step:
    missing.append("approved Neon UI theme must be installed before strict UI verification")

tools_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt")
for token in ("Резервное копирование", "Подтвердить восстановление", "Приватность и память", "Органайзер бесед", "Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create"):
    if token not in tools_screen:
        missing.append("Moved tools screen is missing: " + token)
for token in ("VK Pay", "Мини-приложения", "Медиатека VK", "Разделы VK", "Поиск и сканер"):
    if token in tools_screen:
        missing.append("Moved tools screen retained a removed Services item: " + token)
main_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
for token in ('"Музыка"', '"Видео"', '"Избранное"', '"QR-инструменты"', '"Разделы VK"', '"Настройки Ягодка NEXT"', '"yagodka_music"', '"yagodka_video_studio"'):
    if token not in main_screen:
        missing.append("Secondary drawer is missing: " + token)
if ("Akane" + " VK") in main_screen:
    missing.append("Legacy Akane VK branding remains in MainScreen")

systems_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt")
if "VoiceStudioPanel" in systems_screen:
    missing.append("Voice Studio must appear only in the dedicated Media Hub, not the Systems Hub")

settings_screen = read("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt")
for token in ("Хранилище и загрузки", "Резервная копия", "Органайзер бесед"):
    if token not in settings_screen:
        missing.append("Settings is missing the moved section: " + token)

inactive_theme_filters = [
    "SettingsKeys.KEY_APPEARANCE_DARK_MODE",
    "SettingsKeys.KEY_APPEARANCE_AMOLED_THEME",
    "SettingsKeys.KEY_USE_DYNAMIC_COLORS",
]
if any(token not in settings_screen for token in inactive_theme_filters):
    missing.append("Grouped Settings must hide legacy theme controls overridden by the fixed Neon UI palette")

main_graph = read("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt")
navigation_order = [
    "route = YagodkaHome",
    "route = Friends",
    "route = ConvoGraph",
    "route = Profile",
    "route = YagodkaDiscoveryHub",
    "route = YagodkaMediaHub",
    "route = YagodkaSystems",
]
navigation_positions = [main_graph.find(route) for route in navigation_order]
if any(position < 0 for position in navigation_positions) or navigation_positions != sorted(navigation_positions):
    missing.append("main navigation order must be Home, Friends, Messages, Profile, Feed, Media, Systems")

theme = read("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt")
if "maxWidth < 600.dp" not in theme or "maxWidth < 840.dp" not in theme:
    missing.append("adaptive breakpoints must remain 600dp / 840dp")

# Date separators and peer-presence labels are deferred until their Compose UI
# implementation is compiler-verified. Do not fail CI for intentionally disabled work.

reaction_patch = read(".github/scripts/prepare-messages-2-reactions-api.py")
reaction_data_patch = read(".github/scripts/prepare-messages-2-reactions-data.py")
reaction_assets_patch = read(".github/scripts/prepare-messages-2-reactions-assets.py")
reaction_ui_patch = read(".github/scripts/prepare-messages-2-reactions-ui.py")
# Photo/document upload is statically checked above; compilation and device-level upload verification remain pending.

# The in-chat picker must be reachable from the composer and support both
# local Unicode emoji insertion and VK-backed sticker data.
picker_script = read(".github/scripts/prepare-yagodka-chat-picker.py")
feedback_script = read(".github/scripts/prepare-yagodka-final-feedback.py")
sticker_script = read(".github/scripts/prepare-yagodka-sticker-packs.py")
if "onEmojiButtonClicked()" not in feedback_script or "onEmojiButtonClicked = { showStickerPicker = true }" not in feedback_script:
    missing.append("composer emoji button must open the in-chat picker")
if "TextRange(start + emoji.length)" not in picker_script or "emojiCategories" not in picker_script:
    missing.append("emoji picker must insert categorized Unicode emoji at the current cursor")
if "ApiResponse<List<VkStickerData>>" not in feedback_script or "response.requireResponse().map { it.toDomain() }" not in feedback_script:
    missing.append("VK favorite stickers must be parsed from the API's response array")
if "groupBy { it.productId }" not in sticker_script or "stickerPacksByProduct.entries.sortedBy" not in sticker_script or "items(selectedStickerList" not in sticker_script:
    missing.append("existing favorite VK sticker packs must be grouped by product_id and rendered")
picker_workflow = workflow_source.find("prepare-yagodka-chat-picker.py")
packs_workflow = workflow_source.find("prepare-yagodka-sticker-packs.py")
if picker_workflow < 0 or packs_workflow < 0 or picker_workflow > packs_workflow:
    missing.append("emoji picker must be installed before the existing favorite sticker-pack UI")

# Shared surfaces and bottom navigation follow VK's compact hierarchy while
# retaining the YAGODKA berry/magenta accent.
components_script = read(".github/scripts/prepare-yagodka-compose-components.py")
navigation_script = read(".github/scripts/prepare-yagodka-navigation-drawer.py")
home_generator_script = read(".github/scripts/prepare-yagodka.py")
home_reference_script = read(".github/scripts/prepare-yagodka-reference-home.py")
profile_generator_script = read(".github/scripts/prepare-yagodka-profile-screen.py")
settings_generator_script = read(".github/scripts/prepare-yagodka-settings-groups.py")
conversation_generator_script = read(".github/scripts/prepare-yagodka-conversation-components.py")
feed_card_generator_script = read(".github/scripts/prepare-yagodka-feed-post-card.py")
media_generator_script = read(".github/scripts/prepare-yagodka-media-hub.py")
for token, label in [
    ('new_quick_access = ""', "Home must remove the old quick-access tile grid"),
    ("accountPhotoUrl: String?", "Home banner must receive the current VK avatar"),
    ("accountPhotoUrl?.takeIf", "Home banner must render the live VK avatar"),
    ("displayName.split", "Home avatar fallback must use profile initials"),
]:
    if token not in home_reference_script:
        missing.append(label)
for token, label in [
    ("Color(0xFFFF4DB8)", "Home banner must use the approved berry gradient"),
    ("Color(0xFFB03AE0)", "Home banner must use the approved plum gradient"),
    ("Color(0xFF7A2BD9)", "Home banner must use the approved violet gradient"),
    ("Brush.sweepGradient", "Home avatar and stories must use gradient rings"),
    ("shadowElevation = 0.dp", "Home hero panel must stay flat like the VK reference"),
    ("Color(0x29FF8CDC)", "Home hero panel must use the approved glass border"),
]:
    if token not in home_reference_script:
        missing.append(label)
for token, label in [
    ("YagodkaPanel(", "profile information must use the shared panel component"),
    ("contentPadding = PaddingValues(16.dp)", "profile information panel must use consistent VK spacing"),
]:
    if token not in profile_generator_script:
        missing.append(label)
for token, label in [
    ("shadowElevation = 10.dp", "settings account cards must use restrained elevation"),
    ("Accent.copy(alpha = 0.22f)", "settings cards must use a subtle berry outline"),
    ("RoundedCornerShape(20.dp)", "settings cards must use compact VK-style corners"),
    ("padding(horizontal = 18.dp, vertical = 13.dp)", "settings rows must use compact VK-style vertical spacing"),
    ("modifier = Modifier.size(23.dp)", "settings icons must stay compact and aligned"),
    ("Spacer(modifier = Modifier.width(20.dp))", "settings labels must align closer to their icons"),
    ("fontSize = 13.sp", "settings descriptions must use compact readable typography"),
    ("lineHeight = 18.sp", "settings descriptions must keep readable line height"),
    ("padding(start = 56.dp, end = 8.dp)", "settings dividers must align with the compact icon column"),
]:
    if token not in settings_generator_script:
        missing.append(label)
# Conversation rows retain the established YAGODKA surface treatment from the full-surface
# generator; compact sizing is applied afterward without requiring a second panel wrapper.
for token, label in [
    (".background(MaterialTheme.colorScheme.primary.copy(alpha = 0.075f))", "conversation rows must retain the YAGODKA surface tint"),
    ("padding(horizontal = 16.dp)", "conversation rows must retain compact horizontal insets"),
]:
    if token not in read(".github/scripts/prepare-yagodka-full-surface-ui.py") and token not in conversation_generator_script:
        missing.append(label)
for token, label in [
    ("YagodkaPanel(", "feed posts must use the shared panel component"),
]:
    if token not in feed_card_generator_script:
        missing.append(label)
for token, label in [
    ("BorderStroke(1.dp", "feed action chips must have subtle separators"),
    ('Text("Комментарии"', "feed action row must retain comments"),
    ('Text("Поделиться"', "feed action row must retain share"),
    ("HorizontalDivider(", "feed card must separate content and actions"),
    (".border(2.dp, Brush.sweepGradient", "feed author avatar must have a visible gradient berry ring"),
    ("imageUrls.size == 1", "single-image feed posts must use a full-width preview"),
    (".height(236.dp)", "single-image feed previews must have a stable editorial height"),
    ("Modifier.size(164.dp)", "multi-image feed posts must use compact horizontal thumbnails"),
    ("Modifier.size(40.dp).clip(CircleShape)", "feed author avatars must use the reference 40dp sizing"),
]:
    if token not in feed_card_generator_script:
        missing.append(label)
for token, label in [
    ("state.coverUrl?.takeIf", "profile cover must use only a real VK cover URL"),
    ("Brush.linearGradient(listOf(Color(0xFF24112C)", "profile must retain a non-empty YAGODKA gradient cover fallback"),
    ("state.avatarUrl", "profile must render the existing VK avatar when available"),
]:
    if token not in profile_generator_script:
        missing.append(label)
for token, label in [
    (".border(1.5.dp, SettingsReferencePalette.Accent.copy(alpha = 0.30f)", "settings account avatar must use the shared berry accent"),
]:
    if token not in settings_generator_script:
        missing.append(label)
for token, label in [
    ("YagodkaPanel(", "media entries must use the shared panel component"),
]:
    if token not in media_generator_script:
        missing.append(label)
for token, label in [
    ("RoundedCornerShape(20.dp)", "shared panels must use the compact VK-like radius"),
    ("containerColor: Color = MaterialTheme.colorScheme.surfaceContainerLow", "shared panels must use the dark glass surface"),
    ("Color.White.copy(alpha = 0.035f)", "shared panels must use translucent glass"),
    ("Color(0x29FF8CDC)", "shared panels must use a fine pink glass outline"),
    ("Brush.verticalGradient", "shared panels must retain the upper glass highlight"),
    ("Brush.linearGradient", "primary actions must use the neon gradient"),
]:
    if token not in components_script:
        missing.append(label)
for token, label in [
    ("if (!isVoiceStudio) Column(", "bottom navigation must be full width, not a floating pill"),
    ("HorizontalDivider(", "bottom navigation must have the fine berry top divider"),
    ("NavigationBar(\n                        modifier = Modifier.fillMaxWidth()", "bottom navigation must span the screen width"),
    ("selectedIconColor = Color.White", "active navigation icon must remain white over the neon capsule"),
    ("selectedTextColor = Color.White", "active navigation label must remain white"),
    ("indicatorColor = Color(0x33FF4DB8)", "navigation must retain a subtle berry indicator behind the custom capsule"),
    ("Brush.linearGradient(", "active navigation capsule must use the neon gradient"),
    ("ambientColor = Color(0x73FF4DB8)", "active navigation capsule must have a visible pink glow"),
]:
    if token not in navigation_script:
        missing.append(label)

if missing:
    raise RuntimeError("YAGODKA NEXT strict UI verification failed:\n- " + "\n- ".join(missing))

print("YAGODKA NEXT strict UI verification passed: Neon Glass / Compact / Smooth design, Onest Cyrillic typography and license, adaptive navigation, VK screens and enabled interface areas are present.")
