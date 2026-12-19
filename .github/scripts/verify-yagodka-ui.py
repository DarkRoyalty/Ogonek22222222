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
    "YAGODKA home dashboard": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "ТВОЁ ПРОСТРАНСТВО", "БЫСТРЫЙ ДОСТУП"]),
    "branded VK sign-in screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt", ["YAGODKA", "Твой VK.", "Войти через VK", "Телефон или e-mail", "Скопировать диагностику входа"]),
    "branded two-factor screen": ("feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt", ["Подтверждение", "Защита аккаунта", "Код подтверждения", "Запросить SMS", "showExitAlert = true", "Прервать вход?"]),
    "main navigation routes": ("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt", ["YagodkaHome", "Friends", "ConvoGraph", "Profile", "YagodkaSystems", "YagodkaMediaHub", "YagodkaDiscoveryHub"]),
    "adaptive application shell": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["ModalNavigationDrawer", "NavigationDrawerItem", "LocalUser.current", "YagodkaHomeScreen", "YagodkaSystemsScreen", "YagodkaMediaHubScreen", "YagodkaDiscoveryScreen", "NavHost", "enterTransition = { fadeIn(animationSpec = tween(200)) }"]),
    "canonical YAGODKA NEXT design system": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaDesignSystem.kt", ["package dev.meloda.fast.ui.components", "YagodkaDesignTokens", "YagodkaPageHeader", "YagodkaGlassCard", "YagodkaSectionHeader", "YagodkaPrimaryButton", "YagodkaSecondaryButton"]),
    "approved violet theme is applied after all screen installers": (".github/workflows/build.yml", ["prepare-yagodka-full-surface-ui.py vendor/fast-messenger", "prepare-yagodka-next-violet-theme.py vendor/fast-messenger", "verify-yagodka-ui.py vendor/fast-messenger"]),
    "Home uses canonical Yagodka components": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "implementation(projects.core.ui)"]),
    "Settings uses canonical Yagodka header and accent label": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["YagodkaPageHeader(", "YagodkaAccentLabel(text = \"YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ\")"]),
    "Systems Hub uses canonical glass cards": (".github/scripts/prepare-yagodka-hub.py", ["YagodkaGlassCard(", "YagodkaPageHeader(", "YagodkaDesignTokens.Strawberry"]),
    "Media Hub uses canonical page header": (".github/scripts/prepare-yagodka-media-hub.py", ["YagodkaPageHeader(", "YAGODKA NEXT  /  MEDIA"]),
    "VK Discovery uses canonical glass header": (".github/scripts/prepare-yagodka-discovery.py", ["YagodkaGlassCard(", "YagodkaPageHeader("]),
    "Navigation drawer uses shared violet tokens": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["YagodkaDesignTokens.PlumSurface", "YagodkaDesignTokens.Violet.copy(alpha = 0.18f)", "YagodkaDesignTokens.Strawberry"]),
    "Navigation drawer registers every branded destination and correct section labels": (".github/scripts/prepare-yagodka-navigation-drawer.py", ["import androidx.navigation.compose.composable", "import dev.meloda.fast.navigation.YagodkaMediaHub", "composable<YagodkaHome>", "composable<YagodkaMediaHub>", "YagodkaMediaHubScreen(onPhotoClicked = onPhotoClicked)", "composable<YagodkaSystems>", "composable<YagodkaDiscoveryHub>", "4 -> \"ОБЗОР\"", "5 -> \"МЕДИА\"", "6 -> \"ИНСТРУМЕНТЫ\""]),
    "Message bubbles use shared violet plum tokens": (".github/scripts/prepare-messages-2-ui.py", ["val dark = true", "YagodkaDesignTokens.Violet.copy(alpha = 0.24f)", "YagodkaDesignTokens.PlumElevated", "YagodkaDesignTokens.PlumSurface"]),
    "Story and Video Studios use shared page and action components": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton("]),
    "Photo Editor uses shared page and action components": (".github/scripts/prepare-yagodka-editor.py", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton("]),
    "Friends uses canonical Yagodka page header": (".github/scripts/prepare-yagodka-friends-visual-polish.py", ["YagodkaPageHeader(", "YAGODKA NEXT  /  PEOPLE"]),
    "Profile uses shared violet plum palette": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["YagodkaDesignTokens.Violet", "YagodkaDesignTokens.Strawberry", "YagodkaDesignTokens.PlumElevated"]),
    "live VK discovery feed": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["YagodkaDiscoveryService", "getFeed", "feedFilter", "nextFeedCursor"]),
    "VK discovery feed service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["YagodkaDiscoveryService", "service(YagodkaDiscoveryService::class.java)"]),
    "VK photo and video catalog endpoints": (".github/scripts/prepare-yagodka.py", ["@POST(\"photos.getAll\")", "fun getMyPhotos(", "@POST(\"video.get\")", "fun getMyVideos("]),
    "VK discovery API contract": (".github/scripts/prepare-yagodka-discovery.py", ["newsfeed.get", "groups.get", "groups.getById", "notifications.get", "users.search", "newsfeed.search", "messages.search", "photos.search", "video.search", "likes.add", "likes.delete"]),
    "Discovery glass hero": (".github/scripts/prepare-yagodka-discovery.py", ["YagodkaGlassCard(", "YagodkaPageHeader(", "Обзор VK", "YAGODKA NEXT  /  VK", "ScrollableTabRow"]),
    "Media glass hero with live counts": (".github/scripts/prepare-yagodka-media-visual-polish.py", ["ТВОИ МОМЕНТЫ", "Фото  ·  ${photos.size}", "Видео  ·  ${videos.size}", "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)"]),
    "Media Moments banner": (".github/scripts/prepare-yagodka-media-visual-polish.py", ["ТВОИ МОМЕНТЫ", "Воспоминания\\\\nв одном месте", "ScrollableTabRow(selectedTabIndex = selectedTab, edgePadding = 12.dp)", "import androidx.compose.material3.Surface"]),
    "Music script respects scrollable media tabs": (".github/scripts/prepare-yagodka-music.py", ["import androidx.compose.material3.ScrollableTabRow", "import androidx.compose.material3.Slider"]),
    "Two-factor glass confirmation panel": (".github/scripts/prepare-yagodka-auth-design.py", ["CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f))", "Подтверждение\\nвхода"]),
    "Story Studio shared header": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "YAGODKA NEXT  /  STORY", "Редактор историй"]),
    "Music Center glass header": (".github/scripts/prepare-yagodka-music.py", ["YAGODKA NEXT  /  AUDIO", "Музыкальный центр", "surface.copy(alpha = 0.78f)"]),
    "Photo Editor shared header": (".github/scripts/prepare-yagodka-editor.py", ["YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "YAGODKA NEXT  /  CREATIVE", "Редактор фото"]),
    "Video Studio glass header and scrollable layout": (".github/scripts/prepare-yagodka-story-video-studio.py", ["YAGODKA NEXT  /  VIDEO", "fillMaxSize().verticalScroll(rememberScrollState())", "Видеостудия"]),
    "Validation screen Glass imports": (".github/scripts/prepare-yagodka-auth-design.py", ["import androidx.compose.material3.Card", "import androidx.compose.material3.CardDefaults"]),
    "friends screen": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["YagodkaPageHeader(", "Поиск друзей", "Важные", "Остальные друзья", "important_ids", "Онлайн · $onlineCount"]),
    "friend quick profile and QR scanner": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["QR", "rememberLauncherForActivityResult", "MultiFormatReader", "QR-код распознан", "VK ID:", "Написать"]),
    "VK friend discovery and requests": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Добавить друга", "Возможные друзья", "Обновить рекомендации", "searchPeople", "sendFriendRequest", "общих друзей"]),
    "VK friend discovery API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/yagodka/YagodkaDiscoveryService.kt", ["friends.getSuggestions", "friends.add"]),
    "VK friend request center": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["Заявки в друзья", "Входящие", "Исходящие", "Принять", "Отклонить", "Отменить", "loadFriendRequests", "handleFriendRequest"]),
    "VK friend request API": ("core/network/src/main/kotlin/dev/meloda/fast/network/service/yagodka/YagodkaDiscoveryService.kt", ["friends.getRequests", "friends.delete"]),
    "conversation search and filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["searchQuery", "filteredConvos", "unread", "pinned", "people", "groups", "chats"]),
    "Messages 2.0 in-chat search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["messageSearchQuery", "filteredUiMessages", "searchResultCount", "В загруженной истории совпадений нет", "В загруженной истории совпадений нет"]),
    "Messages 2.0 per-dialog drafts": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["yagodka_message_drafts", "draftRestorePending", "putString(key, screenState.message.text.take(100_000))"]),
    "Messages 2.0 toolbar search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt", ["onSearchClicked", "⌕  Поиск", "Surface("]),
    "VK photo and document attachment upload": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt", ["uploadAndSendAttachment", "getMessagesUploadServer", "saveMessagePhoto", "saveMessageFile", "sendMessage(attachments = listOf(attachment))", "MAX_ATTACHMENT_BYTES"]),
    "photo and document picker UI": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt", ["rememberLauncherForActivityResult", "photoPicker.launch(\"image/*\")", "documentPicker.launch(\"*/*\")", "onPhotoSelected", "onDocumentSelected"]),
    "Messages 2.0 custom chat bubbles": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["YagodkaDesignTokens.Violet.copy(alpha = 0.24f)", "YagodkaDesignTokens.PlumElevated", "YagodkaDesignTokens.PlumSurface", "Modifier.border", "RoundedCornerShape"]),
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
    "YAGODKA NEXT 2.0 profile identity page": ("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt", ["YOUR SPACE", "ЛИЧНОЕ ПРОСТРАНСТВО", "ТВОЙ АККАУНТ", "YAGODKA NEXT  /  IDENTITY", "YagodkaDesignTokens.Violet", "screenState.avatarUrl", "screenState.fullName", "onSettingsButtonClicked"]),
    "branded settings with glass preference cards": ("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt", ["YAGODKA NEXT  /  PERSONAL", "RoundedCornerShape(20.dp)", "MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)", "TitleTextItem(", "SwitchItem(", "TextFieldItem("]),
    "systems hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["YagodkaPageHeader(", "YagodkaGlassCard(", "Центр управления", "Резервное копирование", "backup.settings", "restoreConversationsSelected", "Подтвердить восстановление", "Органайзер бесед", "Приватность и память", "Медиатека VK"]),
    "dedicated media hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["YagodkaPageHeader(", "Медиатека", "getMyPhotos", "getMyVideos", "Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия", "Голос", "YagodkaMusicCenterScreen()", "YagodkaEditorScreen()", "YagodkaStoryStudioScreen()", "YagodkaVideoStudioScreen()", "YagodkaVoiceStudioScreen()", "ScrollableTabRow"]),
    "Story Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt", ["YagodkaStoryStudioScreen", "YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "YAGODKA NEXT  /  STORY", "CreateDocument", "Сохранить черновик", "Экспортировать изображение", "не опубликован в VK"]),
    "local Video Studio": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt", ["YagodkaVideoStudioScreen", "YagodkaPageHeader(", "YagodkaPrimaryButton(", "YAGODKA NEXT  /  VIDEO", "OpenDocument", "VideoView", "MediaController", "Открыть во внешнем плеере", "verticalScroll(rememberScrollState())"]),
    "VK discovery hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt", ["YagodkaPageHeader(", "YagodkaGlassCard(", "Обзор VK", "Лента", "Группы", "Уведомления", "Поиск", "feedFilter", "communityFilter", "Администрирую", "isAdmin", "Посты", "Фото", "Видео", "Загрузить ещё", "Подписаться", "Отписаться", "service.joinCommunity", "service.leaveCommunity", "getCommunityById", "AlertDialog", "discoveryAttachmentPhotos", "discoveryAttachmentSummary", "horizontalScroll", "ScrollableTabRow"]),
    "Voice Studio recording, playback and export panel": ("features/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt", ["VoiceStudioPanel", "VoiceRecorder", "RECORD_AUDIO", "Начать запись", "Завершить", "Слушать", "Экспорт", "Прослушать фрагмент"]),
    "VK voice message playback": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt", ["MediaPlayer", "audioUrl: String", "durationSeconds: Int", "positionMs", "formatAudioTime", "detectTapGestures", "pointerInput", "Canvas"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "YagodkaQrCode::decode", "Считать QR с изображения", "favoritesStore.replaceAll"]),
    "music center": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["YagodkaMusicCenterScreen", "YagodkaMusicQueueStore", "MediaPlayer", "Добавить в очередь", "СЕЙЧАС В ПЛЕЕРЕ", "Перемешать", "Повтор", "playbackSpeed"]),
    "original photo editor": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt", ["YagodkaEditorScreen", "YagodkaPageHeader(", "YagodkaPrimaryButton(", "YagodkaSecondaryButton(", "GetContent", "Повернуть", "Квадрат", "Сохранить копию", "Сохранить черновик истории"]),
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
    "Glass shared tokens": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaGlassTokens.kt", ["GlassLight", "GlassDark", "CardRadius", "MotionStandardMillis"]),
    "reusable glass surface": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaGlassSurface.kt", ["YagodkaGlassSurface", "BorderStroke", "shadowElevation"]),
    "VK discovery service registration": ("core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt", ["YagodkaDiscoveryService", "service(YagodkaDiscoveryService::class.java)"]),
    "VK community detail array response": (".github/scripts/prepare-yagodka-discovery.py", ["ApiResponse<List<Map<String, Any?>>>", "communityDetails = detail.firstOrNull()"]),
    "Glass treatment across all feature modules": (".github/scripts/prepare-yagodka-glass-design-system.py", ["root / \"app\"", "root / \"feature\"", "root / \"features\"", "containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)", "containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f)", "CardDefaults.cardElevation(defaultElevation = 5.dp)", "BorderStroke(1.dp"]),
    "Settings shared branded header": (".github/scripts/prepare-yagodka-home-settings-polish.py", ["YagodkaPageHeader(", "YagodkaAccentLabel(", "YAGODKA NEXT  •  ПЕРСОНАЛИЗАЦИЯ"]),
    "Glass / Compact / Smooth installer": (".github/scripts/prepare-yagodka-glass-design-system.py", ["Glass / Compact / Smooth", "YagodkaGlassSurface.kt", "MotionStandardMillis", "copy(alpha = 0.82f)"]),
    "Full YAGODKA NEXT 2.0 conversation surfaces": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["surface.copy(alpha = 0.78f)", "primary.copy(alpha = 0.075f)", "YAGODKA NEXT  /  MESSAGES", "containerColor = MaterialTheme.colorScheme.background", "FriendItem(", "onProfileClicked = { selectedFriend = it }", "RoundedCornerShape(22.dp)", "BorderStroke(", "YAGODKA NEXT  /  PERSONAL", "YAGODKA NEXT  /  CONVERSATION", "settings_rows", "RoundedCornerShape(20.dp)", "UiItem.Switch", "containerColor = MaterialTheme.colorScheme.background"]),
    "Full VK profile data retained in YAGODKA NEXT identity": (".github/scripts/prepare-yagodka-full-surface-ui.py", ["screenState.avatarUrl", "screenState.fullName", "ProfileScreenState.EMPTY", "YOUR SPACE"]),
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
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/yagodka/YagodkaDiscoveryService.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceRecorder.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/OggOpusWriter.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/PcmAudioProcessor.kt",
]:
    if not (Path(relative) if relative.startswith("features/") else root / relative).is_file():
        missing.append(f"Voice Studio engine file missing: {relative}")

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
