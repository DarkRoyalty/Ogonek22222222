#!/usr/bin/env python3
"""Verify the generated YAGODKA NEXT Neon UI tokens and reusable Compose components."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
errors = []


def read(path: str) -> str:
    target = Path(path)
    if not target.is_absolute():
        target = Path.cwd() / target
    if not target.is_file():
        errors.append(f"missing verification input: {path}")
        return ""
    return target.read_text(encoding="utf-8")

theme = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt"
components = root / "core/ui/src/main/kotlin/dev/meloda/fast/ui/components/YagodkaComponents.kt"

checks = {
    Path(".github/scripts/prepare-yagodka-navigation-drawer.py"): (
        "MaterialTheme.colorScheme.primaryContainer",
        "MaterialTheme.colorScheme.surfaceVariant",
        "MaterialTheme.colorScheme.onSurfaceVariant",
        "selectedContainerColor = MaterialTheme.colorScheme.secondaryContainer",
        "MaterialTheme.colorScheme.surface.copy(alpha = 0.96f)",
        "MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.72f)",
        "MaterialTheme.colorScheme.onPrimaryContainer"
    ),
    Path(".github/scripts/prepare-yagodka-next-violet-theme.py"): (
        "YAGODKA NEXT NEON UI palette", "0xFFB238F5", "0xFFFF5BBE", "Внешний вид · Neon UI"
    ),
    Path(".github/scripts/prepare-yagodka-neon-ui.py"): (
        "0xFFB238F5", "0xFFFF5BBE", "0xFF08050E", "YAGODKA purple-pink Neon UI applied across generated screens"
    ),
    Path("features/voice-studio/src/main/kotlin/dev/meloda/yagodka/voice/VoiceStudioPanel.kt"): (
        "0xFFB238F5", "0xFFE3A6FF", "0xFF6320A0"
    ),
    Path(".github/scripts/prepare-yagodka.py"): (
        "selectedIconColor = MaterialTheme.colorScheme.primary",
        "unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant",
        "indicatorColor = MaterialTheme.colorScheme.secondaryContainer",
        "containerColor = MaterialTheme.colorScheme.surface",
        "background(MaterialTheme.colorScheme.background)"
    ),
    theme: (
        "object Colors", "object Spacing", "object Radius", "object Sizes",
        "object Typography", "object Motion", "TextPrimary", "TouchTarget", "LikeActive", "Online", "Separator", "Color(0xFFB238F5)", "Color(0xFFFF5BBE)"
    ),
    components: (
        "fun YagodkaPanel(", "fun YagodkaActionChip(",
        "fun YagodkaSectionHeader(", "fun YagodkaCell(",
        "fun YagodkaButton(", "YagodkaDesignTokens", "shadowElevation = 12.dp", "primary.copy(alpha = 0.58f)", "primary.copy(alpha = 0.62f)", "defaultElevation = 10.dp"
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaFeedPostCard.kt": (
        "fun YagodkaFeedPostCard(", "YagodkaPanel(", "onLike", "onShare",
        "YagodkaDesignTokens.Colors.LikeActive", "authorAvatarUrl", "publishedAt",
        "DropdownMenu(", "onAuthorClick", "onOpen()", "onShare()",
        "selectedImage", "Оригинал изображения публикации", "AlertDialog("
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt": (
        "YagodkaFeedPostCard(", "row.postOwnerId", "service.addLike", "Intent.ACTION_SEND",
        '"extended" to "1"', "peopleById", "groupsById", "authorAvatarUrl", "publishedAt",
        "YagodkaFeedRepository", "YagodkaStoryStrip", "discoveryAttachmentPhotos",
        "discoveryAttachmentSummary", "service.addLike",
        "Intent.ACTION_SEND", "YagodkaFeedPostCard("
    ),
    root / "core/database/src/main/kotlin/dev/meloda/fast/database/yagodka/YagodkaFeedCache.kt": (
        "@Entity(tableName = \"feed_posts\")", "YagodkaFeedCacheDao", "getLatest(filterKey: String)",
        "replaceSnapshot(", "insertAll(", "deleteOlderThan(", "YagodkaFeedDatabase",
        "filterKey", "WHERE filterKey = :filterKey"
    ),
    root / "core/database/src/main/kotlin/dev/meloda/fast/database/di/DatabaseModule.kt": (
        "YagodkaFeedDatabase", "yagodka-feed-cache", "feedCacheDao()"
    ),
    root / "core/data/src/main/kotlin/dev/meloda/fast/data/api/yagodka/YagodkaFeedCacheRepository.kt": (
        "class YagodkaFeedCacheRepository", "getSnapshot(filterKey: String)", "replaceSnapshot(", "pruneOlderThan("
    ),
    root / "core/data/src/main/kotlin/dev/meloda/fast/data/di/DataModule.kt": (
        "singleOf(::YagodkaFeedCacheRepository)", "singleOf(::YagodkaFeedRepository)", "YagodkaFeedRepository"
    ),
    root / "core/data/src/main/kotlin/dev/meloda/fast/data/api/yagodka/YagodkaFeedRepository.kt": (
        "class YagodkaFeedRepository", "service.getNewsfeed(params)", "cache.getSnapshot(filterKey)",
        "cache.replaceSnapshot(posts)", "start_from"
    ),
    root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt": (
        "YagodkaPanel(", "convo.isUnread", "MaterialTheme.colorScheme.onSurface"
    ),
    root / "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt": (
        "YAGODKA NEXT  /  MESSAGES", "MaterialTheme.colorScheme.primary",
        "Scaffold("
    ),
    root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt": (
        "YAGODKA NEXT  /  CONVERSATION", "Modifier.animateContentSize()",
        "MaterialTheme.typography.titleMedium", "YagodkaActionChip("
    ),
    root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt": (
        "SettingsReferencePalette", "title_settings", "settingsSearch", "Поиск настроек",
        "SettingsNavigationRow", "onSettingsItemClicked", "onSettingsItemValueChanged"
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt": (
        "fun YagodkaMediaHubScreen(", "YagodkaPanel(", "Фото", "Видео", "YagodkaActionChip("
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt": (
        "YagodkaPanel(", "Редактор фото", "Предпросмотр отредактированного фото"
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt": (
        "YagodkaPanel(", "Редактор историй", "Предпросмотр истории"
    ),
    root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt": (
        "YagodkaPanel(", "Видеостудия", "VideoView"
    ),
    root / "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt": (
        "fun ProfileRoute(", "fun ProfileScreen(", "screenState.avatarUrl",
        "screenState.fullName", "Моя страница", "onSettingsButtonClicked",
        "onPhotoClicked", "ProfileScreenState.EMPTY"
    ),
    root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt": (
        "YagodkaActionChip(", "Поиск"
    ),
    root / "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt": (
        "YagodkaSectionHeader(", "Твои люди"
    ),
}
base_generator = read(".github/scripts/prepare-yagodka.py")
for fixed_color in ("containerColor = Color(0xFF100D17)", "color = Color(0xFF241827)", "color = Color(0xFFC7B5C9)"):
    if fixed_color in base_generator:
        errors.append("Profile and settings must use shared Material theme tokens: " + fixed_color)

base_generator = read(".github/scripts/prepare-yagodka.py")
for path, required in checks.items():
    if not path.is_file():
        errors.append(f"missing generated source: {path}")
        continue
    content = path.read_text(encoding="utf-8")
    absent = [value for value in required if value not in content]
    if absent:
        errors.append(f"{path}: missing " + ", ".join(absent))

settings_polish = read(".github/scripts/prepare-yagodka-home-settings-polish.py")
if "Color(0xFFA463FF)" in settings_polish:
    errors.append("Settings header must use the shared Material theme accent, not a fixed color")

if errors:
    raise RuntimeError("YAGODKA design-system verification failed:\n- " + "\n- ".join(errors))

print("YAGODKA purple-pink Neon UI design-system contract passed: shared glow tokens, reusable components, VK feed, conversations, profile, friends, media and settings surfaces.")
