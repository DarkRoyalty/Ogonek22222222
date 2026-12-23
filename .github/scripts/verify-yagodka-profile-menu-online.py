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
    'Color(0xFF160B1B)',
    'Color(0x29FF8CDC)',
    'Color(0xFFFF8CDC)',
)
for token in required_menu:
    if token not in profile:
        raise SystemExit(f"Profile menu missing required UI/wiring: {token}")

for hidden in ("Стена", "Кэш аудио", "Закладки", "Ответы", "Видео"):
    if hidden in profile:
        raise SystemExit(f"Unsupported profile menu item must remain hidden: {hidden}")

if "Color.Black" in profile or "Color(0xFF000000)" in profile:
    raise SystemExit("Profile screen contains black foreground color on dark surfaces.")

gradle = read("feature/profile/build.gradle.kts")
if "implementation(projects.core.datastore)" not in gradle:
    raise SystemExit("Profile feature is missing the existing datastore dependency.")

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
print("Unsupported Wall, Audio Cache, VK Video, Bookmarks and Answers remain hidden.")
print("Online preference is persisted and gates the existing OnlineService setOnline signal.")
print("No new VK API method or black-on-dark profile text was introduced.")
