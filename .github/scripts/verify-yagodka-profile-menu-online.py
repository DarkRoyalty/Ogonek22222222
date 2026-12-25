#!/usr/bin/env python3
"""Verify the persisted online preference and OnlineService integration."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# The canonical YAGODKA profile is implemented in com.vknofeelings.app.
# These legacy Kate-style passes target the retired Fast Messenger profile
# screen and are intentionally not run against the canonical application.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger profile pass for canonical YAGODKA.")
    raise SystemExit(0)


def read(relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


profile = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt")
required = (
    "showOnlineDialog",
    "state.fullName",
    "state.avatarUrl",
    "state.online?.let { online ->",
    "if (online) Color(0xFF48D597) else MutedText",
    "AppSettings.Activity.sendOnlineStatus = true",
    "AppSettings.Activity.sendOnlineStatus = false",
    "userSettings.onSendOnlineStatusChanged(true)",
    "userSettings.onSendOnlineStatusChanged(false)",
    "Быть онлайн, когда приложение запущено",
    "По возможности быть оффлайн",
    'Text("Отмена", color = Pink)',
    "Color(0xF40E0810)",
    "Color(0x29FF8CDC)",
    "Brush.horizontalGradient(listOf(Pink, Purple, Violet))",
)
for token in required:
    if token not in profile:
        raise SystemExit(f"Profile online preference is missing: {token}")

if "showProfileMenu" in profile or "ProfileMenuRow(" in profile:
    raise SystemExit("Legacy full-screen profile drawer must be replaced by the anchored overflow menu.")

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

print("Profile online preference verified: local persistence, immediate selection, existing OnlineService guard.")
print("Legacy side-panel menu is absent; the profile overflow menu is verified by its dedicated verifier.")
print("No new VK API method or black-on-dark profile text was introduced.")
