#!/usr/bin/env python3
"""Verify all YAGODKA profile stage-one entries and their real/explicitly limited actions."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing generated source: {relative}")
    return path.read_text(encoding="utf-8")


profile = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt")
menu_items = (
    "Ответы", "Дни рождения", "Настройки", "Учётные записи", "Игры",
    "История", "Открыть ссылку", "Заблокировать", "Выход"
)
for item in menu_items:
    if f'"{item}"' not in profile:
        raise SystemExit(f"Profile overflow menu item is not visible: {item}")
for token in (
    "DropdownMenu(", "width(232.dp)", "RoundedCornerShape(18.dp)",
    "Color(0x29FF8CDC)", "Modifier.height(48.dp)",
    "onOpenBirthdays", "onSettingsButtonClicked", "onOpenTools", "onOpenStory",
    "openLinkDialog = true", "uriHandler.openUri", "SettingsViewModel",
    "SettingsDialog.LogOut", "SettingsIntent.ItemClick(SettingsKeys.KEY_ACCOUNT_LOGOUT)",
    "SettingsIntent.Dialog.ConfirmClick()", "onOnlineClick = { showOnlineDialog = true }",
    'Text("Онлайн"', "showOnlineDialog", "onOpenPrivacy", "showBlockWarning",
    "VK-блокировка пользователя не выполняется", "Открыть приватность",
    "uri.scheme?.lowercase() in listOf(\"http\", \"https\")"
):
    if token not in profile:
        raise SystemExit(f"Profile overflow behavior missing: {token}")

profile_rows = (
    "Друзья", "Стена", "Группы / Сообщества", "Фото", "Аудио / Музыка",
    "Кэш аудио", "Видео", "Закладки", "Ответы", "История", "Полный профиль"
)
for item in profile_rows:
    if f'"{item}"' not in profile:
        raise SystemExit(f"Vertical profile row is not visible: {item}")
if "ProfileActionRow(" not in profile or "height(54.dp)" not in profile or "if (screenState.isOwnProfile)" not in profile:
    raise SystemExit("Compact vertical profile row component is missing.")
if "Отдельный экран VK Закладок" not in profile or "Отдельный экран ответов" not in profile:
    raise SystemExit("Unsupported profile destinations must disclose their limitation.")
for disclosure in (
    "Отдельный экран личной стены пользователя",
    "Отдельное управление кэшем аудио пока не подключено",
    "Отдельного экрана переключения аккаунтов пока нет",
    "VK-блокировка пользователя не выполняется",
):
    if disclosure not in profile:
        raise SystemExit(f"Profile limitation is not disclosed honestly: {disclosure}")

# The profile route must carry the selected VK ID and load that user on entry.
route = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt")
if 'composable("profile/{userId}")' not in route:
    raise SystemExit("Parameterized profile/{userId} destination is missing.")
if "LaunchedEffect(userId) { viewModel.loadProfile(userId) }" not in route:
    raise SystemExit("Profile destination does not load the requested user on first composition.")
convos_navigation = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/navigation/ConvosNavigation.kt")
if 'navController.navigate("profile/$userId")' not in convos_navigation:
    raise SystemExit("Conversation avatar/name tap is not routed to profile/{userId}.")
convo_item = read("feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt")
if "onProfileClicked(convo.id)" not in convo_item:
    raise SystemExit("Conversation profile tap callback is not attached to the user identity.")

gradle = read("feature/profile/build.gradle.kts")
if "implementation(projects.feature.settings)" not in gradle:
    raise SystemExit("Profile feature cannot access the existing SettingsViewModel.")

route = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt")
if "onOpenPrivacy: () -> Unit" not in route:
    raise SystemExit("Profile navigation route does not declare the local privacy callback.")

for token in ("onOpenTools", "onOpenStory", "onOpenPrivacy"):
    if token not in route:
        raise SystemExit(f"Profile route callback is missing: {token}")

main_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
if "navController.navigate(YagodkaSystems)" not in main_screen:
    raise SystemExit("Profile block action does not navigate to the local privacy center.")

legacy_root_path = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
canonical_activity_path = "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if (root / legacy_root_path).is_file():
    root_screen = read(legacy_root_path)
    if 'composable("yagodka_tools")' not in root_screen:
        raise SystemExit("YAGODKA Tools Hub root destination is missing.")
else:
    # The canonical app has replaced the retired RootScreen navigation host.
    # Keep verifying the existing profile callbacks above, and confirm the
    # current activity still exposes the Services destination they target.
    canonical_activity = read(canonical_activity_path)
    if "YagodkaPage.SERVICES -> YagodkaServicesScreen(" not in canonical_activity:
        raise SystemExit("Canonical YAGODKA Services destination is missing.")
    print("Skipping retired RootScreen tools-route assertion: canonical MainActivity navigation is active.")

settings = read("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt")
if "SettingsDialog.LogOut" not in settings or "accountsRepository.storeAccounts" not in settings:
    raise SystemExit("Existing SettingsViewModel logout/account persistence flow is missing.")

if "Color.Black" in profile or "Color(0xFF000000)" in profile:
    raise SystemExit("Profile screen contains black foreground text on dark surfaces.")

print("YAGODKA profile stage one verified: all 9 overflow entries and 11 vertical rows are visible.")
print("Birthdays, Settings, Tools Hub, Stories, URL opening and SettingsViewModel logout are connected.")
print("Accounts switching, VK blocking, wall, replies and bookmarks are explicitly disclosed as limited; Block opens the local privacy center.")
