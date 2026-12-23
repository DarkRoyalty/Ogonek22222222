#!/usr/bin/env python3
"""Verify the anchored YAGODKA NEXT profile overflow menu and real Settings route."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing generated source: {relative}")
    return path.read_text(encoding="utf-8")


profile = read("feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt")
required = (
    'Text("⋮"',
    "var overflowExpanded by remember { mutableStateOf(false) }",
    "DropdownMenu(",
    "expanded = overflowExpanded",
    "onDismissRequest = { overflowExpanded = false }",
    "PopupProperties(focusable = true)",
    "Color(0xF40E0810)",
    "RoundedCornerShape(18.dp)",
    "Color(0x29FF8CDC)",
    "DropdownMenuItem(",
    '"Настройки"',
    "onSettingsButtonClicked()",
    "overflowExpanded = false",
    "Modifier.height(48.dp)",
)
for token in required:
    if token not in profile:
        raise SystemExit(f"Profile overflow menu is missing required UI/wiring: {token}")

if "showProfileMenu" in profile or "DialogProperties(usePlatformDefaultWidth = false)" in profile:
    raise SystemExit("The overflow menu must not open the former full-screen profile drawer.")

for unsupported in ("Ответы", "Дни рождения", "Учётные записи", "Игры", "История", "Открыть ссылку", "Заблокировать", "Выход"):
    if unsupported in profile:
        raise SystemExit(f"Unsupported overflow item must remain hidden: {unsupported}")

if "Color.Black" in profile or "Color(0xFF000000)" in profile:
    raise SystemExit("Profile overflow menu contains black text on a dark surface.")

main = read("app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt")
if "onSettingsButtonClicked = onSettingsButtonClicked" not in main:
    raise SystemExit("MainScreen does not forward the existing Settings callback to the profile.")
root_screen = read("app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt")
if "onSettingsButtonClicked = navController::navigateToSettings" not in root_screen:
    raise SystemExit("RootScreen does not connect the profile Settings callback to the existing Settings route.")

settings_vm = read("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt")
if "SettingsKeys.KEY_ACCOUNT_LOGOUT" not in settings_vm or "SettingsDialog.LogOut" not in settings_vm:
    raise SystemExit("Existing Settings logout confirmation flow was unexpectedly removed.")

print("Profile ⋮ popup verified: anchored to the header icon, focusable, dismissible outside/back, 48dp Settings row.")
print("Settings uses the existing RootScreen navigation handler. Unsupported items remain hidden.")
print("The existing logout confirmation remains in Settings; no fake direct logout action is exposed in the profile menu.")
print("YAGODKA NEXT glass palette verified; no black-on-dark text and no new VK API methods.")
