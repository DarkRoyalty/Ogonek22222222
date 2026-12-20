#!/usr/bin/env python3
"""Guard the eight approved YAGODKA NEXT reference screens against accidental removal."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

screens = {
    "01 Home": (
        "feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt",
        ("YAGODKA NEXT", "ТВОЁ ПРОСТРАНСТВО", "БЫСТРЫЙ ДОСТУП", "YagodkaPanel", "onOpenMessages", "onOpenProfile"),
    ),
    "02 Messages list": (
        "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt",
        ("searchQuery", "filteredConvos", "pinned", "unread", "ConvosList("),
    ),
    "03 Conversation": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt",
        ("messageSearchQuery", "filteredUiMessages", "draftRestorePending", "uiMessages = filteredUiMessages"),
    ),
    "04 Profile": (
        "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt",
        ("ТВОЁ ПРОСТРАНСТВО", "yagodka_local_profile_v1", "first_name", "last_name", "avatar_uri", "YagodkaPanel", "Твой профиль", "Изменить данные", "Изменить аватар"),
    ),
    "05 Feed": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("getFeed", "feedFilter", "nextFeedCursor", "YagodkaPanel", "Лента"),
    ),
    "06 Voice recorder": (
        "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt",
        ("VoiceRecorder", "Начать запись", "Завершить", "Слушать", "Экспорт"),
    ),
    "07 Settings": (
        "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
        ("settingsSearch", "Поиск по настройкам", "ПЕРСОНАЛИЗАЦИЯ"),
    ),
    "08 Communities": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt",
        ("getCommunities", "communityFilter", "YagodkaPanel", "Подписаться", "Отписаться", "service.joinCommunity"),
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
        ("localMeta?.alias", "titleMedium.copy(fontWeight = FontWeight.Bold)"),
    ),
    "12 Chat toolbar": (
        "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt",
        ("YagodkaActionChip", "⌕  Поиск", "onSearchClicked"),
    ),
    "13 Navigation drawer": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
        ("ModalNavigationDrawer", "NavigationDrawerItem", "YAGODKA NEXT 2.0", "ТВОЁ ПРОСТРАНСТВО VK", "АККАУНТ", "bottomNavigationIndexes"),
    ),
    "14 Systems Hub": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
        ("YagodkaPanel", "Инструменты", "Резервное копирование", "Приватность и память", "Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create"),
    ),
    "15 Media Hub": (
        "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt",
        ("YagodkaPanel", "Твоя медиатека", "Фото · ${photos.size}", "Видео · ${videos.size}", "↻  Обновить", "refreshKey"),
    ),
    "16 Settings design": (
        "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt",
        ("settingsSearch", "Поиск по настройкам", "ТВОЯ ЯГОДКА", "Настрой всё под себя", "YagodkaPanel(", "ПЕРСОНАЛИЗАЦИЯ"),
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

if missing:
    raise RuntimeError("Eight-screen reference verification failed:\n- " + "\n- ".join(missing))

print("YAGODKA NEXT screen contract passed: Home, Messages, Conversation, Profile, Feed, Voice, Settings, Communities, Friends, shared chat surfaces, navigation drawer, Systems Hub and Media Hub.")
