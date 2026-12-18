#!/usr/bin/env python3
"""Fail the CI build if a required Yagodka NEXT interface area disappears."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(relative: str) -> str:
    # Repository-level CI scripts live beside the submodule, not inside it.
    candidate = Path(relative) if relative.startswith(".github/") else root / relative
    if not candidate.is_file():
        raise RuntimeError(f"Required interface source is missing: {relative}")
    return candidate.read_text(encoding="utf-8")
checks = {
    "main navigation routes": ("app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt", ["YagodkaHome", "Friends", "ConvoGraph", "Profile", "YagodkaSystems", "YagodkaMediaHub"]),
    "adaptive application shell": ("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt", ["YagodkaAdaptiveWindow", "NavigationBar", "NavigationRail", "YagodkaHomeScreen", "YagodkaSystemsScreen", "YagodkaMediaHubScreen"]),
    "live home feed": ("feature/home/src/main/kotlin/dev/meloda/yagodka/home/YagodkaHomeScreen.kt", ["NewsfeedService", "feedItems", "storyItems", "myGroups"]),
    "friends screen": ("feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt", ["ТВОЁ ОКРУЖЕНИЕ", "Друзья", "uiFriends.toList().count { it.onlineStatus.isOnline() }", "СЕЙЧАС В СЕТИ"]),
    "conversation search and filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["searchQuery", "filteredConvos", "unread", "pinned", "people", "groups", "chats"]),
    "Messages 2.0 in-chat search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["messageSearchQuery", "filteredUiMessages", "searchResultCount", "В загруженной истории совпадений нет", "В загруженной истории совпадений нет"]),
    "Messages 2.0 per-dialog drafts": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt", ["yagodka_message_drafts", "draftRestorePending", "putString(key, screenState.message.text.take(100_000))"]),
    "Messages 2.0 toolbar search": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt", ["onSearchClicked", "Text(\"Поиск\""]),
    "Messages 2.0 custom chat bubbles": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt", ["Color(0xFF71334F)", "Color(0xFF29232D)", "Modifier.border", "RoundedCornerShape"]),
    "Messages 2.0 reply preview": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/ReplyContainer.kt", [".border(", "FontWeight.SemiBold", "RoundedCornerShape"]),


    "local conversation metadata filters": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt", ["local_archive", "localSearchText", "loadYagodkaLocalConvoMetadata"]),
    "local conversation aliases and labels": ("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt", ["localMeta?.alias", "Локальный архив"]),
    "profile screen": ("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt", ["screenState.fullName", "screenState.avatarUrl", "ТВОЯ СТРАНИЦА", "ИНФОРМАЦИЯ", "ProfileInfoRow", "Открыть VK"]),
    "searchable settings": ("feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt", ["settingsSearch", "Поиск по настройкам", "ПЕРСОНАЛИЗАЦИЯ", "Собери интерфейс под себя"]),
    "systems hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Центр управления", "Резервное копирование", "AppSettings.Appearance.selectedColorScheme", "backup.settings", "restoreSettingsSelected", "Восстановить выбранное", "Органайзер бесед", "Приватность и память", "Медиатека VK"]),
    "dedicated media hub": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["ТВОЯ БИБЛИОТЕКА", "Медиатека", "getMyPhotos", "getMyVideos", "Фото", "Видео", "Музыка", "Документы", "Голос", "YagodkaVoiceStudioScreen()"]),
    "dedicated Voice Studio screen": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVoiceStudioScreen.kt", ["YagodkaVoiceStudioScreen", "VoiceRecorder", "RECORD_AUDIO", "Начать запись", "Завершить", "Прослушать", "Экспорт OGG"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "YagodkaQrCode::decode", "Считать QR с изображения", "favoritesStore.replaceAll"]),
    "music center": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt", ["YagodkaMusicCenterScreen", "YagodkaMusicQueueStore", "MediaPlayer", "Добавить в очередь", "СЕЙЧАС В ПЛЕЕРЕ", "Перемешать", "Повтор", "playbackSpeed"]),
    "original photo editor": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt", ["YagodkaEditorScreen", "GetContent", "Повернуть", "Квадрат", "Сохранить копию", "Сохранить черновик истории"]),
    "biometric privacy gate": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaPrivacyGate.kt", ["YagodkaPrivacyGate", "BiometricPrompt", "BIOMETRIC_STRONG", "Приложение заблокировано"]),
    "notification privacy modes": ("app/src/main/kotlin/dev/meloda/fast/util/NotificationsUtils.kt", ["YagodkaPrivacyCenter", "safeTitle", "safeContent", "safeBigText"]),
    "privacy settings controls": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Предпросмотр уведомлений", "Локальная блокировка"]),
    "local favorites and QR tools": ("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt", ["Избранное и QR-инструменты", "YagodkaFavoritesStore", "YagodkaQrCode.create", "favoritesStore.replaceAll"]),
    "theme engine": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt", ["YagodkaThemePresets", "strawberryLight", "YagodkaWindowClass"]),
    "unified berry/plum Material 3 palette": ("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt", ["0xFF963D65", "0xFFF0A9C6", "0xFFFFF8FB", "0xFF171117", "surfaceContainerHighest"]),
    "Messages 2.0 attachment queue and upload state": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt", ["pendingAttachments", "isUploadingAttachments", "onPendingAttachmentRemoved", "Загружаем вложения в VK"]),
    "Messages 2.0 Android system picker": ("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryRoute.kt", ["OpenMultipleDocuments", "copyPickedAttachment", "onAttachmentsPicked"]),
}
missing = []
for label, (relative, anchors) in checks.items():
    source = read(relative)
    absent = [anchor for anchor in anchors if anchor not in source]
    if absent:
        missing.append(f"{label} ({relative}): {', '.join(absent)}")

for relative in [
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceRecorder.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/OggOpusWriter.kt",
    "feature/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/PcmAudioProcessor.kt",
]:
    if not (root / relative).is_file():
        missing.append(f"Voice Studio engine file missing: {relative}")

theme = read("core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaThemePresets.kt")
if "maxWidth < 600.dp" not in theme or "maxWidth < 840.dp" not in theme:
    missing.append("adaptive breakpoints must remain 600dp / 840dp")

messages_model = read("core/ui/src/main/kotlin/dev/meloda/fast/ui/model/vk/MessageUiItem.kt")
if "val timestamp: Long" not in messages_model:
    missing.append("Messages 2.0 message timestamp missing")

messages_mapper = read("core/domain/src/main/kotlin/dev/meloda/fast/domain/util/MessageUiMapper.kt")
if "timestamp = date.toLong()" not in messages_mapper:
    missing.append("Messages 2.0 timestamp mapping missing")

messages_screen = read("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt")
if "peerPresenceLabel" not in messages_screen or "isPeerOnline" not in messages_screen:
    missing.append("Messages 2.0 real peer presence header missing")

messages_list = read("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt")
if "MessageDateSeparator" not in messages_list or "Instant.ofEpochSecond" not in messages_list or "fadeInSpec = tween(180)" not in messages_list:
    missing.append("Messages 2.0 calendar date separators missing")

reaction_patch = read(".github/scripts/prepare-messages-2-reactions-api.py")
reaction_data_patch = read(".github/scripts/prepare-messages-2-reactions-data.py")
reaction_assets_patch = read(".github/scripts/prepare-messages-2-reactions-assets.py")
reaction_ui_patch = read(".github/scripts/prepare-messages-2-reactions-ui.py")
attachment_patch = read(".github/scripts/prepare-messages-2-attachments.py")
for anchor in ["getMessagesReactions", "sendReaction", "deleteReaction", "getReactedPeers", "mapToState"]:
    if anchor not in reaction_data_patch:
        missing.append(f"Messages 2.0 reaction repository/domain wiring missing: {anchor}")
for endpoint in ["messages.getMessagesReactions", "messages.sendReaction", "messages.deleteReaction", "messages.getReactedPeers"]:
    if endpoint not in reaction_patch:
        missing.append(f"Messages 2.0 reaction API patch missing endpoint: {endpoint}")

for anchor in ["messages.getReactionsAssets", "reaction_ids", "small_animation", "getReactionsAssets"]:
    if anchor not in reaction_assets_patch:
        missing.append(f"Messages 2.0 VK reaction asset catalog wiring missing: {anchor}")

for anchor in ["onReactionSelected", "getMessagesReactions", "selectedByMe", "DropdownMenu", "refreshMessageReactions", "availableReactions", "sendReaction", "deleteReaction"]:
    if anchor not in reaction_ui_patch:
        missing.append(f"Messages 2.0 reaction UI/synchronization missing: {anchor}")

for anchor in [
    "OpenMultipleDocuments",
    "getMessagesUploadServer",
    "photosRepository.uploadPhoto",
    "saveMessagePhoto",
    "videosRepository.save",
    "videosRepository.upload",
    "filesRepository.uploadFile",
    "saveMessageFile",
    "sendMessageWithAttachments",
    "attachments = attachments",
    "onPendingAttachmentRemoved",
    "AsyncImage",
    "pendingAttachments.value.forEach { it.file.delete() }",
    "saveMessagePhoto",
    "saveMessageFile"
]:
    if anchor not in attachment_patch:
        missing.append(f"Messages 2.0 attachment upload pipeline missing: {anchor}")

if missing:
    raise RuntimeError("YAGODKA NEXT strict UI verification failed:\n- " + "\n- ".join(missing))

print("YAGODKA NEXT strict UI verification passed: adaptive navigation, unified themes, profile/settings/media/systems screens, Messages 2.0 reactions and photo/document/video attachment pipeline are present.")
