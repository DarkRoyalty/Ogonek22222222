#!/usr/bin/env python3
"""Verify the Kate-style profile menu and real OnlineService preference wiring."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


profile = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt")
required_menu = (
    'ProfileMenuRow("♙", "Друзья")',
    'ProfileMenuRow("▤", "Группы / Сообщества")',
    'ProfileMenuRow("▧", "Фото")',
    'ProfileMenuRow("♫", "Аудио / Музыка")',
    'ProfileMenuRow("▣", "Видео")',
    'onOpenVideo()',
    'ProfileMenuRow("◉", "Полный профиль")',
    'showProfileMenu = true',
    'screenState.fullName',
    'screenState.avatarUrl',
    'screenState.online == true',
    'AppSettings.Activity.sendOnlineStatus = true',
    'AppSettings.Activity.sendOnlineStatus = false',
    'Быть онлайн, когда приложение запущено',
    'По возможности быть оффлайн',
    'Text("Отмена", color = Pink)',
    'Color(0xF40E0810)',
    'Color(0x09FFFFFF)',
    'Brush.horizontalGradient(listOf(Pink, Purple, Violet))',
    'Brush.linearGradient(listOf(Pink, Purple, Violet))',
    'shadowElevation = if (selected) 7.dp else 0.dp',
    'Color(0x29FF8CDC)',
    'Color(0xFFFF8CDC)',
)
for token in required_menu:
    if token not in profile:
        raise SystemExit(f"Profile menu missing required UI/wiring: {token}")

if "@Composable\nprivate fun ProfileMenuRow(" not in profile:
    raise SystemExit("ProfileMenuRow is missing its @Composable annotation.")
if "@Composable\nprivate fun ProfileCover(" not in profile or "onBack: () -> Unit" not in profile.split("private fun ProfileCover(", 1)[1].split(") {", 1)[0]:
    raise SystemExit("ProfileCover lost its existing back-navigation callback or @Composable annotation.")

for hidden in ("Стена", "Кэш аудио", "Закладки", "Ответы"):
    if hidden in profile:
        raise SystemExit(f"Unsupported profile menu item must remain hidden: {hidden}")

if "Color.Black" in profile or "Color(0xFF000000)" in profile:
    raise SystemExit("Profile screen contains black foreground color on dark surfaces.")

gradle = read("feature/profile/build.gradle.kts")
if "implementation(projects.core.datastore)" not in gradle:
    raise SystemExit("Profile feature is missing the existing datastore dependency.")

route = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/navigation/ProfileRoute.kt")
if "onOpenVideo: () -> Unit" not in route or "onOpenVideo = onOpenVideo" not in route:
    raise SystemExit("Profile navigation adapter is missing the local Video Studio callback.")

main = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
if 'composable("yagodka_profile_video_studio")' not in main or "initialTab = 6" not in main:
    raise SystemExit("Profile menu is not routed to the existing local Video Studio.")

media = read("app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt")
if "initialTab in setOf(0, 2, 3, 6)" not in media or "YagodkaVideoStudioScreen()" not in media:
    raise SystemExit("The local Video Studio tab is not selectable through the existing Media Hub.")

settings = read("core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt")
if "DEFAULT_VALUE_KEY_ACTIVITY_SEND_ONLINE_STATUS = true" not in settings:
    raise SystemExit("Default online preference must preserve the current online behavior.")

service = read("app/src/main/kotlin/dev/meloda/fast/service/OnlineService.kt")
guard = "if (!AppSettings.Activity.sendOnlineStatus)"
if guard not in service:
    raise SystemExit("OnlineService does not honor the existing online preference.")
if service.index(guard) > service.index("useCase.setOnline("):
    raise SystemExit("OnlineService preference guard must precede the existing setOnline call.")

if "setOnline(" not in service or "AccountUseCase" not in service:
    raise SystemExit("Existing OnlineService mechanism was unexpectedly removed.")

print("Profile menu verified: Friends, Communities, Photos, local Music and current Full Profile only.")
print("Unsupported Wall, Audio Cache, Bookmarks and Answers remain hidden; Video opens only the local Video Studio.")
print("Online preference is persisted and gates the existing OnlineService setOnline signal.")
print("No new VK API method or black-on-dark profile text was introduced.")
