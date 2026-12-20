#!/usr/bin/env python3
"""Fail the CI build if a required Yagodka NEXT interface area disappears."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(relative: str) -> str:
    # Repository-level CI scripts live beside the submodule, not inside it.
    candidate = Path(relative) if relative.startswith((".github/", "features/")) else root / relative
    if not candidate.is_file():
        raise RuntimeError(f"Required interface source is missing: {relative}")
    return candidate.read_text(encoding="utf-8")
checks = {
    "Android Parcelable compatibility": ("app/src/main/kotlin/dev/meloda/fast/presentation/CrashActivity.kt", ["parcelableUriExtra", "Build.VERSION_CODES.TIRAMISU"]),
    "YAGODKA home dashboard": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["YAGODKA NEXT", "С возвращением", "ТВОЁ ПРОСТРАНСТВО", "БЫСТРЫЙ ДОСТУП", "YagodkaPanel(", "Color(0xFFA463FF)"]),
    "YAGODKA NEXT branded splash": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt", ["private fun YagodkaSplash()", "Ягодка", "ТВОЁ ПРОСТРАНСТВО В VK", "showYagodkaSplash", "delay(1400)"]),
    "branded VK sign-in screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt", ["YAGODKA", "Твой VK.", "Войти через VK", "Телефон или e-mail", "Скопировать диагностику входа", "Color(0xFFA463FF)", "Color(0xFF241A38)"]),
    "branded two-factor screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt", ["Подтверждение", "Защита аккаунта", "Код подтверждения", "Запросить SMS", "showExitAlert = true", "Прервать вход?"]),
    "main navigation routes": ("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt", ["YagodkaHome", "Friends", "ConvoGraph", "Profile", "YagodkaSystems", "YagodkaMediaHub", "YagodkaDiscoveryHub"]),
    "adaptive application shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["ModalNavigationDrawer", "NavigationDrawerItem", "LocalUser.current", "YagodkaHomeScreen", "YagodkaSystemsScreen", "YagodkaMediaHubScreen", "YagodkaDiscoveryScreen", "yagodkaEnterTransition"]),
    "shared YAGODKA violet accent tokens": ("core/designsystem/src/main/kotlin/dev/meloda/yagodka/designsystem/YagodkaDesignSystem.kt", ["val Accent = Color(0xFFA463FF)", "val AccentSoft = Color(0xFFD8C2FF)", "val RailIndicator = Color(0xFF4A2398)"]),
    "live VK discovery feed": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["NewsfeedService", "getNewsfeed", "feedFilter", "nextFeedCursor"]),
    "VK discovery feed service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["NewsfeedService", "service(NewsfeedService::class.java)"]),
    "VK photo, video and documents catalog endpoints": (".github/scripts/prepare-yagodka.py", ["@POST(\"photos.getAll\")", "fun getMyPhotos(", "@POST(\"video.get\")", "fun getMyVideos(", "@POST(\"docs.get\")", "fun getMyDocuments("]),
    "VK documents catalog UI and file opening": (".github/scripts/prepare-yagodka-media-hub.py", ["service.getMyDocuments(", "parseDocumentEntries(payload, accountId)", "var documentError by remember", "Документы пока не найдены", "entry.openUrl?.let", "openUrl = url"]),
    "independent media catalog error states": (".github/scripts/prepare-yagodka-media-hub.py", ["var photoError by remember", "var videoError by remember", "photoError = photoResult.exceptionOrNull()?.message", "videoError = videoResult.exceptionOrNull()?.message"]),
    "VK media catalog pagination": (".github/scripts/prepare-yagodka-media-hub.py", ["rememberCoroutineScope()", "fun loadMorePhotos()", "fun loadMoreVideos()", "fun loadMoreDocuments()", "photoOffset.toString()", "videoOffset.toString()", "documentOffset.toString()", "(photos + next).distinctBy { it.key }", "(videos + next).distinctBy { it.key }", "(documents + next).distinctBy { it.key }", "Загрузить ещё"]),
    "VK discovery API contract": (".github/scripts/prepare-yagodka-discovery.py", ["newsfeed.get", "groups.get", "groups.getById", "notifications.get", "users.search", "newsfeed.search", "messages.search", "photos.search", "video.search", "likes.add", "likes.delete"]),
    "Discovery glass hero": (".github/scripts/prepare-yagodka-discovery.py", ["Обзор VK", "CardDefaults.cardElevation(defaultElevation = 5.dp)", "YAGODKA NEXT  /  VK"]),
    "Media glass hero with live counts": (".github/scripts/prepare-yagodka-media-hub.py", ["Твоя медиатека", "Фото · ${photos.size}", "Видео · ${videos.size}", "YAGODKA NEXT  /  MEDIA"]),
    "Media Moments banner": (".github/scripts/prepare-yagodka-media-hub.py", ["ТВОИ МОМЕНТЫ", "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)", "YagodkaActionChip("]),
    "Music script respects scrollable media tabs": (".github/scripts/prepare-yagodka-music.py", ["import androidx.compose.material3.ScrollableTabRow", "import androidx.compose.material3.Slider"]),
    "Music generator relies on the existing media hub LaunchedEffect import": (".github/scripts/prepare-yagodka-music.py", ["import androidx.compose.runtime.DisposableEffect", "import androidx.compose.runtime.Composable", "fun YagodkaMusicCenterScreen()"]),
    "Two-factor glass confirmation panel": (".github/scripts/prepare-yagodka-auth-design.py", ["CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f))", "Подтверждение\\nвхода"]),
    "Story Studio glass header": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YAGODKA NEXT  /  STORY", "Редактор историй", "surface.copy(alpha = 0.78f)"]),
    "Music Center glass header": (".github/scripts/prepare-yagodka-music.py", ["YAGODKA NEXT  /  AUDIO", "Музыкальный центр", "surface.copy(alpha = 0.78f)"]),
    "Photo Editor glass header": (".github/scripts/prepare-yagodka-editor.py", ["YAGODKA NEXT  /  CREATIVE", "Редактор фото", "surface.copy(alpha = 0.78f)"]),
    "Video Studio glass header and scrollable layout": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YAGODKA NEXT  /  VIDEO", "fillMaxSize().verticalScroll(rememberScrollState())", "Видеостудия"]),
    "Validation screen Glass imports": (".github/scripts/prepare-yagodka-auth-design.py", ["import androidx.compose.material3.Card", "import androidx.compose.material3.CardDefaults"]),
    "friends screen": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Поиск друзей", "Важные", "Остальные друзья", "important_ids", "Онлайн · $onlineCount"]),
    "friend quick profile and QR scanner": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["QR", "rememberLauncherForActivityResult", "MultiFormatReader", "QR-код распознан", "VK ID:", "Написать"]),
    "VK friend discovery and requests": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Добавить друга", "Возможные друзья", "Обновить рекомендации", "searchPeople", "sendFriendRequest", "общих друзей"]),
    "VK friend discovery API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt", ["friends.getSuggestions", "friends.add"]),
    "VK friend request center": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Заявки в друзья", "Входящие", "Исходящие", "Принять", "Отклонить", "Отменить", "loadFriendRequests", "handleFriendRequest"]),
    "VK friend request API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/newsfeed/NewsfeedService.kt", ["friends.getRequests", "friends.delete"]),
    "conversation search and filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["searchQuery", "filteredConvos", "unread", "pinned", "people", "groups", "chats"]),
    "Messages 2.0 in-chat search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["messageSearchQuery", "filteredUiMessages", "searchResultCount", "В загруженной истории совпадений нет"]),
    "Messages 2.0 per-dialog drafts": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["yagodka_message_drafts", "draftRestorePending", "putString(key, screenState.message.text.take(100_000))"]),
    "Messages 2.0 toolbar search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt", ["onSearchClicked", "⌕  Поиск", "YagodkaActionChip("]),
    "VK photo and document attachment upload": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt", ["uploadAndSendAttachment", "getMessagesUploadServer", "saveMessagePhoto", "saveMessageFile", "sendMessage(attachments = listOf(attachment))", "MAX_ATTACHMENT_BYTES"]),
    "photo and document picker UI": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt", ["rememberLauncherForActivityResult", "photoPicker.launch(\"image/*\")", "documentPicker.launch(\"*/*\")", "onPhotoSelected", "onDocumentSelected"]),
    "Messages 2.0 custom chat bubbles": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["Color(0xFF45236F)", "Color(0xFF241A38)", "Color(0xFFC9B6F0)", "Modifier.border", "RoundedCornerShape"]),
    "Messages 2.0 reaction picker and counters": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["DropdownMenu", "onReactionSelected", "availableReactions", "AsyncImage"]),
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
    "YAGODKA NEXT independent editable local profile": ("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt", ["ТВОЁ ПРОСТРАНСТВО", "yagodka_local_profile_v1", "Изменить данные", "Изменить аватар", "takePersistableUriPermission", "onSettingsButtonClicked"]),
    "searchable settings preserves section context and empty state": ("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt", ["settingsSearch", "Поиск по настройкам", "visibleSettings", "currentSection: UiItem.Title?", "matches += section", "Ничего не найдено", "ПЕРСОНАЛИЗАЦИЯ", "Собери интерфейс под себя"]),
    "systems hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Центр управления", "Резервное копирование", "backup.settings", "restoreConversationsSelected", "Подтвердить восстановление", "Органайзер бесед", "Приватность и память", "Медиатека VK"]),
    "Systems Hub shared design panels": (".github/scripts/prepare-yagodka-hub.py", ["import dev.meloda.fast.ui.components.YagodkaPanel", "YagodkaPanel(", "Локальные данные хранятся на этом устройстве", "HubAccent = androidx.compose.ui.graphics.Color(0xFFA463FF)"]),
    "compact Yagodka navigation drawer": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["top = 18.dp, bottom = 13.dp", "Modifier.size(42.dp)", "verticalArrangement = Arrangement.spacedBy(3.dp)", "drawerContainerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.98f)", "selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer", "tint = if (selectedItemIndex == index) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant"]),
    "four-tab bottom navigation and secondary drawer sections": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["NavigationBar(", "NavigationBarItem(", "navigationItems.indexOfFirst { it.route == ConvoGraph }", "ConvoGraph -> \"Сообщения\"", "YagodkaDiscoveryHub -> \"Лента\"", "Profile -> \"Профиль\"", "Friends -> \"Друзья\"", "YagodkaMediaHub -> \"МЕДИА\"", "YagodkaSystems -> \"ИНСТРУМЕНТЫ\"", "if (index !in bottomNavigationIndexes)", "onSettingsButtonClicked()", "\"АККАУНТ\"", "painterResource(", "item.selectedIconResId", "MaterialTheme.colorScheme.secondaryContainer", "MaterialTheme.colorScheme.onSurfaceVariant", "findStartDestination()", "saveState = true", "restoreState = true", "val homeIndex =", "val friendsIndex =", "val messagesIndex =", "val profileIndex =", "bottomNavigationIndexes.size == 4"]),
    "dedicated media hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["ТВОЯ БИБЛИОТЕКА", "Медиатека", "getMyPhotos", "getMyVideos", "Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос", "YagodkaMusicCenterScreen()", "YagodkaEditorScreen()", "YagodkaStoryStudioScreen()", "YagodkaVideoStudioScreen()", "YagodkaVoiceStudioScreen()", "ScrollableTabRow"]),
    "Story Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt", ["YagodkaStoryStudioScreen", "YAGODKA NEXT  /  STORY", "CreateDocument", "Сохранить черновик", "Экспортировать изображение", "не опубликован в VK"]),
    "local Video Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt", ["YagodkaVideoStudioScreen", "YAGODKA NEXT  /  VIDEO", "OpenDocument", "VideoView", "MediaController", "Открыть во внешнем плеере", "verticalScroll(rememberScrollState())"]),
    "VK discovery hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["Обзор VK", "Лента", "Группы", "Уведомления", "Поиск", "feedFilter", "communityFilter", "Администрирую", "isAdmin", "Посты", "Фото", "Видео", "Загрузить ещё", "Подписаться", "Отписаться", "service.joinCommunity", "service.leaveCommunity", "getCommunityById", "AlertDialog", "discoveryAttachmentPhotos", "discoveryAttachmentSummary", "horizontalScroll", "ScrollableTabRow"]),
    "Voice Studio recording, playback and export panel": ("features/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt", ["VoiceStudioPanel", "VoiceRecorder", "RECORD_AUDIO", "Начать запись", "Завершить", "Слушать", "Экспорт", "Прослушать фрагмент"]),
    "VK voice message playback": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt", ["MediaPlayer", "audioUrl: String", "durationSeconds: Int", "positionMs", "formatAudioTime", "detectTapGestures", "pointerInput", "Canvas"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "YagodkaQrCode::decode", "Считать QR с изображения", "favoritesStore.replaceAll"]),
    "music center": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["YagodkaMusicCenterScreen", "YagodkaMusicQueueStore", "MediaPlayer", "Добавить в очередь", "СЕЙЧАС В ПЛЕЕРЕ", "Перемешать", "Повтор", "playbackSpeed"]),
    "Music player releases failed sources and clears stale player state": (".github/scripts/prepare-yagodka-music.py", ["next.setOnErrorListener { media, what, extra ->", "if (player.value === media) player.value = null", "if (player.value === next) player.value = null"]),
    "original photo editor": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt", ["YagodkaEditorScreen", "GetContent", "Повернуть", "Квадрат", "Сохранить копию", "Сохранить черновик истории"]),
    "biometric privacy gate": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaPrivacyGate.kt", ["YagodkaPrivacyGate", "BiometricPrompt", "BIOMETRIC_STRONG", "Приложение заблокировано"]),
    "biometric privacy gate is active in the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt", ["YagodkaPrivacyGate {", "setContent"]),
    "notification preview privacy integration": ("app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt", ["YagodkaPrivacyCenter", "safeTitle", "safeContent", "safeBigText", "PREVIEW_FULL", "PREVIEW_HIDDEN"]),
    "media hub route is reachable from the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["composable<YagodkaMediaHub>", "YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked)"]),
    "discovery hub route is reachable from the app shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["composable<YagodkaDiscoveryHub>", "YagodkaDiscoveryScreen()"]),
    "notification privacy modes": ("app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt", ["YagodkaPrivacyCenter", "safeTitle", "safeContent", "safeBigText"]),
    "privacy settings controls": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Предпросмотр уведомлений", "Локальная блокировка"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "favoritesStore.replaceAll"]),
    "theme engine": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt", ["YagodkaThemePresets", "strawberryLight", "YagodkaWindowClass"]),
    "unified berry/plum Material 3 palette": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt", ["0xFF8F3D68", "0xFFF0B0CF", "0xFFF7F1F8", "0xFF151019", "surfaceContainerHighest"]),
    "approved violet dark palette (YAGODKA NEXT 2.0)": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt", ["YAGODKA NEXT 2.0 violet palette", "0xFFA463FF", "0xFF0C0813", "surfaceContainerHighest", "ForceBrandDarkTheme"]),
    "Settings hides inactive theme controls": (".github/scripts/prepare-yagodka-next-violet-theme.py", ["appearanceList = listOf(", "appearanceMultiline", "appearanceUseSystemFont", "appearanceLanguage", "Внешний вид · фиолетовая тема"]),
    "Glass shared tokens": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaGlassTokens.kt", ["GlassLight", "GlassDark", "CardRadius", "MotionStandardMillis"]),
    "Canonical YAGODKA Compose components": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaComponents.kt", ["YagodkaPanel", "YagodkaSectionHeader", "YagodkaPrimaryButton", "YagodkaSecondaryButton", "YagodkaTextField", "YagodkaActionChip", "YagodkaTag"]),
    "Home uses canonical components": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["YagodkaPanel(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton("]),
    "Home module consumes core UI": (".github/scripts/prepare-yagodka.py", ["implementation(projects.core.ui)"]),
    "Settings polish preserves live Home wiring": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["Home is generated and wired with live VK data", "Never replace that screen here"]),
    "reusable glass surface": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaGlassSurface.kt", ["YagodkaGlassSurface", "BorderStroke", "shadowElevation"]),
    "VK discovery service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["NewsfeedService", "service(NewsfeedService::class.java)"]),
    "VK community detail array response": (".github/scripts/prepare-yagodka-discovery.py", ["ApiResponse<List<Map<String, Any?>>>", "communityDetails = detail.firstOrNull()"]),
    "Glass treatment across all feature modules": (".github/scripts/prepare-yagodka-glass-design-system.py", ["root / \"app\"", "root / \"feature\"", "root / \"features\"", "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)", "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f)", "CardDefaults.cardElevation(defaultElevation = 5.dp)", "BorderStroke(1.dp"]),
    "Settings shared component header": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["YagodkaPanel(modifier = Modifier.fillMaxWidth())", "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ", "dev.meloda.fast.ui.components.YagodkaPanel"]),
    "Friends use canonical panels": (".github/scripts/prepare-yagodka-friends.py", ["YagodkaPanel(", "YagodkaSectionHeader(", "importantFriends", "regularFriends"]),
    "Media Hub uses canonical panels": (".github/scripts/prepare-yagodka-media-hub.py", ["import dev.meloda.fast.ui.components.YagodkaPanel", "YagodkaPanel("]),
    "Media Hub avoids duplicate hero": (".github/scripts/prepare-yagodka-media-visual-polish.py", ["source.count(\"YagodkaPanel(\") < 3", "source.lower().count(\"медиатек\") != 1", "↻  Обновить", "refreshKey", "live VK photo/video counts"]),
    "Messages search uses shared action chip": (".github/scripts/prepare-yagodka-messages-visual-polish.py", ["YagodkaActionChip(", "dev.meloda.fast.ui.components.YagodkaActionChip"]),
    "Profile screen local identity installer": (".github/scripts/prepare-yagodka-official-profile-messages.py", ["yagodka_local_profile_v1", "Изменить данные", "Изменить аватар", "takePersistableUriPermission"]),
    "Official VK-inspired conversation and feed identity pass": (".github/scripts/prepare-yagodka-official-profile-messages.py", ["MaterialTheme.colorScheme.onSurface", "MaterialTheme.colorScheme.onSurfaceVariant", "\"extended\" to \"1\"", "feedGroups", "Сообщество · $sourceName"]),
    "Glass / Compact / Smooth installer": (".github/scripts/prepare-yagodka-glass-design-system.py", ["Glass / Compact / Smooth", "YagodkaGlassSurface.kt", "MotionStandardMillis", "copy(alpha = 0.82f)"]),
    "Full YAGODKA NEXT 2.0 conversation surfaces": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["surface.copy(alpha = 0.78f)", "primary.copy(alpha = 0.075f)", "YAGODKA NEXT  /  MESSAGES", "containerColor = MaterialTheme.colorScheme.background", "FriendItem(", "onProfileClicked = { selectedFriend = it }", "RoundedCornerShape(22.dp)", "BorderStroke(", "YAGODKA NEXT  /  PERSONAL", "YAGODKA NEXT  /  CONVERSATION", "settings_rows", "RoundedCornerShape(20.dp)", "UiItem.Switch", "containerColor = MaterialTheme.colorScheme.background"]),
    "Full VK profile data retained in YAGODKA NEXT identity": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["screenState.avatarUrl", "screenState.fullName", "ProfileScreenState.EMPTY", "YOUR SPACE"]),
    "Live VK profile statistics": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["СТАТИСТИКА VK", "getProfileCounters", "getProfileWall", '"friends"', '"wall"', '"photos"', '"videos"', '"audios"', '"followers"', "statsLoading"]),
    "VK profile account details": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["ИНФОРМАЦИЯ ОБ АККАУНТЕ", "ProfileInfoRow(\"VK ID\", screenState.userId?.toString())", "ProfileInfoRow(\"Дата рождения\", screenState.birthday)", "ProfileInfoRow(\"Статус\", screenState.onlineLabel)"]),
    "Profile hero identity chips": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["VK ID  ${screenState.userId}", "screenState.onlineLabel.orEmpty()", "primaryContainer.copy(alpha = 0.72f)", "secondaryContainer.copy(alpha = 0.72f)"]),
    "Live VK profile wall": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["МОЯ СТЕНА", "Последние записи из VK", '"count" to "10"', 'wall["items"]', "wallPosts.forEach", "likesCount", "commentsCount", "repostsCount"]),
    "VK profile wall pagination": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["wallLoadingMore", "wallTotal", "wallOffset", "fun loadMoreWall()", '"offset" to wallOffset.toString()', "wallPosts = (wallPosts + page).distinctBy", "Загрузить ещё записи", "Показано "]),
    "VK profile wall attachments": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["@Composable\nprivate fun ProfileInfoRow", 'post["attachments"]', 'media["sizes"]', 'media["image"]', "Превью видео", "Фотография в записи"]),
    "VK profile post details and comments": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["getProfileWallComments", "AlertDialog(", "Открыть в VK", "postComments.forEach", "selectedPost = post"]),
    "VK comment avatars and timestamps": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["commentProfiles", "photo_100", "photo_50", "comment[\"date\"]", "Аватар $author", "d MMM, HH:mm"]),
    "VK wall post dates and authors": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["SimpleDateFormat(\"d MMM yyyy, HH:mm\", Locale(\"ru\"))", 'Text("Вы"', "post[\"date\"]"]),
    "VK wall photo viewer": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["selectedImageUrl", "Dialog(onDismissRequest", "Фотография из записи VK"]),
    "VK multi-photo gallery": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["selectedImageUrls", "selectedImageIndex", "Назад", "Далее", "selectedImageUrls.lastIndex"]),
    "VK wall comments API endpoint": (".github/scripts/prepare-yagodka.py", ['@POST("wall.getComments")', "getProfileWallComments"]),
    "VK wall comment creation endpoint": (".github/scripts/prepare-yagodka.py", ['@POST("wall.createComment")', "createProfileWallComment"]),
    "VK profile comment composer": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["Ваш комментарий", "commentDraft", "commentSending", "Отправить комментарий", "createProfileWallComment", "commentSendError"]),
    "VK replies to wall comments": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["replyToCommentId", "replyToAuthor", "reply_to_comment", "Ответить", "Ответ для $target", "Ваш ответ"]),
    "VK wall comment pagination": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["totalPostComments", "loadingMoreComments", '"offset" to postComments.size.toString()', "Загрузить ещё", "distinctBy { it[\"id\"] }"]),
    "VK scrollable comment dialog": (".github/scripts/prepare-yagodka-full-surface-ui.py", [".heightIn(max = 520.dp)", ".verticalScroll(androidx.compose.foundation.rememberScrollState())"]),
    "VK comment reply thread labels": (".github/scripts/prepare-yagodka-full-surface-ui.py", ['comment["reply_to_comment"]', "parentComment", "parentAuthor", "↳ Ответ $parentAuthor", "start = if (parentCommentId != null) 18.dp else 0.dp"]),
    "VK profile likes API": (".github/scripts/prepare-yagodka.py", ['@POST("likes.add")', "addProfileLike", '@POST("likes.delete")', "deleteProfileLike"]),
    "VK post and comment like controls": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["postLikeKey", "commentLikeKey", "profileLikeStates", "profileLikeCounts", "addProfileLike", "deleteProfileLike", "need_likes"]),
    "VK liker list API": (".github/scripts/prepare-yagodka.py", ['@POST("likes.getList")', "getProfileLikeUsers"]),
    "VK liker list UI": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["openLikeUsers", "Кто оценил запись", "Кто оценил комментарий", "photo_100", "VK ID"]),
    "VK profile navigation from liker list": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["likedUserId", 'https://vk.com/id$id', "Открыть профиль", "Intent.ACTION_VIEW"]),
    "VK profile friends and followers API": (".github/scripts/prepare-yagodka.py", ['@POST("friends.get")', "getProfileFriends", '@POST("users.getFollowers")', "getProfileFollowers"]),
    "VK profile friends and followers lists": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["openProfilePeople", "getProfileFriends(params)", "getProfileFollowers(params)", "showProfilePeople", 'enabled = key == "friends" || key == "followers"', "profilePeople.forEach", "Открыть профиль"]),
    "VK profile friends and followers pagination": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["loadProfilePeoplePage", "profilePeopleOffset", "profilePeopleTotal", 'distinctBy { it["id"] }', "Загрузить ещё"]),
    "VK profile friends and followers search": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["profilePeopleQuery", "Поиск по имени или VK ID", "filteredProfilePeople", "По запросу ничего не найдено"]),
    "VK profile statistics endpoints": (".github/scripts/prepare-yagodka.py", ['@POST("users.get")', "getProfileCounters", '@POST("wall.get")', "getProfileWall"]),
    "Onest variable font installer and license": (".github/scripts/prepare-yagodka-onest-font.py", ["Onest%5Bwght%5D.ttf", "OFL.txt", "yagodka_onest_variable.ttf", "YagodkaOnestFamily", "FontWeight.Black"]),
    "Onest installed in the core UI font resources": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/Type.kt", ["YagodkaOnestFamily", "R.font.yagodka_onest_variable", "FontWeight.ExtraBold", "val GoogleSansFamily = YagodkaOnestFamily", "val RobotoFamily = YagodkaOnestFamily"]),
    "Onest applied across Material 3 typography": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/AppTheme.kt", ["fontFamily = YagodkaOnestFamily", "displayLarge", "headlineLarge", "bodyLarge", "labelSmall", "useSystemFont"]),
    "Onest SIL Open Font License is retained": ("core/ui/src/main/assets/fonts/OFL-Onest.txt", ["SIL OPEN FONT LICENSE", "Copyright 2021 The Onest Project Authors"]),
}
missing = []
for label, (relative, anchors) in checks.items():
    source = read(relative)
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{label} ({relative}): {', '.join(absent)}")

for relative in [
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceRecorder.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/OggOpusWriter.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/PcmAudioProcessor.kt",
]:
    if not (Path(relative) if relative.startswith("features/") else root / relative).is_file():
        missing.append(f"Voice Studio engine file missing: {relative}")

workflow_source = read(".github/workflows/build.yml")
violet_step = workflow_source.find("prepare-yagodka-next-violet-theme.py")
verify_step = workflow_source.find("verify-yagodka-ui.py")
if violet_step < 0 or verify_step < 0 or violet_step > verify_step:
    missing.append("approved violet theme must be installed before strict UI verification")

systems_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt")
if "VoiceStudioPanel" in systems_screen:
    missing.append("Voice Studio must appear only in the dedicated Media Hub, not the Systems Hub")

settings_view_model = read("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt")
appearance_start = settings_view_model.find("val appearanceList = listOf(")
appearance_end = settings_view_model.find("\n        )", appearance_start)
if appearance_start < 0 or appearance_end < 0:
    missing.append("Settings appearance list is missing")
else:
    appearance_block = settings_view_model[appearance_start:appearance_end]
    inactive_theme_controls = ["appearanceColorScheme", "appearanceDarkTheme", "appearanceUseAmoledDarkTheme", "appearanceUseDynamicColors"]
    if any(control in appearance_block for control in inactive_theme_controls):
        missing.append("Settings must not expose controls overridden by the fixed violet theme")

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

if missing:
    raise RuntimeError("YAGODKA NEXT strict UI verification failed:\n- " + "\n- ".join(missing))

print("YAGODKA NEXT strict UI verification passed: Glass / Compact / Smooth design, Onest Cyrillic typography and license, adaptive navigation, VK screens and enabled interface areas are present.")
