#!/usr/bin/env python3
"""Replace the profile's temporary side panel with an anchored Kate Pro-style overflow menu."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# The canonical YAGODKA profile is implemented in com.vknofeelings.app.
# These legacy Kate-style passes target the retired Fast Messenger profile
# screen and are intentionally not run against the canonical application.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger profile pass for canonical YAGODKA.")
    raise SystemExit(0)
relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)


# The previous profile drawer was opened by the same three-dot button. Remove
# that full-screen dialog; the new menu is anchored directly to the icon.
source, state_count = re.subn(
    r'^    var showProfileMenu by remember \{ mutableStateOf\(false\) \}\n',
    '',
    source,
    count=1,
    flags=re.M,
)
if state_count != 1:
    raise RuntimeError("Profile menu state anchor was not found exactly once")

source, dialog_count = re.subn(
    r'\n        if \(showProfileMenu\) \{.*?\n        \}\n        if \(showOnlineDialog\)',
    '\n        if (showOnlineDialog)',
    source,
    count=1,
    flags=re.S,
)
if dialog_count != 1:
    raise RuntimeError("Temporary full-screen profile menu dialog was not found")

# Keep Settings on the existing RootScreen -> Settings navigation callback.
replace_once(
    'item { ProfileCover(screenState, { showProfileMenu = true }, onPhotoClicked, onBack) }',
    'item { ProfileCover(screenState, onSettingsButtonClicked, onOpenBirthdays, onPhotoClicked, onBack) }',
    "ProfileCover callback",
)

# Add only the imports used by the anchored popup. Existing imports remain intact.
imports = (
    "import androidx.compose.foundation.border\n"
    "import androidx.compose.material3.DropdownMenu\n"
    "import androidx.compose.material3.DropdownMenuItem\n"
    "import androidx.compose.ui.window.PopupProperties\n"
)
if "import androidx.compose.material3.DropdownMenu\n" not in source:
    replace_once(
        "import androidx.compose.material3.CircularProgressIndicator\n",
        "import androidx.compose.material3.CircularProgressIndicator\n" + imports,
        "DropdownMenu imports",
    )

replace_once(
    "private fun ProfileCover(state: ProfileScreenState, onMenu: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {",
    "private fun ProfileCover(state: ProfileScreenState, onSettingsButtonClicked: () -> Unit, onOpenBirthdays: () -> Unit, onPhotoClicked: (String) -> Unit, onBack: () -> Unit) {",
    "ProfileCover settings callback signature",
)

old_button = '''            if (state.isOwnProfile) {
                Surface(Modifier.size(40.dp).clickable(onClick = onMenu), shape = CircleShape, color = Color(0x667A647F)) {
                    Box(contentAlignment = Alignment.Center) { Text("⋯", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold) }
                }
            }'''
new_button = '''            if (state.isOwnProfile) {
                var overflowExpanded by remember { mutableStateOf(false) }
                Box {
                    Surface(
                        modifier = Modifier.size(40.dp).clickable { overflowExpanded = !overflowExpanded },
                        shape = CircleShape,
                        color = Color(0xCC1A1020),
                        border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x29FF8CDC)),
                        shadowElevation = 5.dp
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Text("⋮", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold)
                        }
                    }
                    DropdownMenu(
                        expanded = overflowExpanded,
                        onDismissRequest = { overflowExpanded = false },
                        modifier = Modifier
                            .width(232.dp)
                            .background(Color(0xF40E0810), RoundedCornerShape(18.dp))
                            .border(1.dp, Color(0x29FF8CDC), RoundedCornerShape(18.dp)),
                        properties = PopupProperties(focusable = true)
                    ) {
                        DropdownMenuItem(
                            text = {
                                Text(
                                    "Дни рождения",
                                    color = MainText,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Medium
                                )
                            },
                            leadingIcon = {
                                Text("♧", color = Color(0xFFFF8CDC), fontSize = 20.sp)
                            },
                            onClick = {
                                overflowExpanded = false
                                onOpenBirthdays()
                            },
                            modifier = Modifier.height(48.dp),
                            contentPadding = PaddingValues(horizontal = 14.dp)
                        )
                        DropdownMenuItem(
                            text = {
                                Text(
                                    "Настройки",
                                    color = MainText,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Medium
                                )
                            },
                            leadingIcon = {
                                Text("⚙", color = Color(0xFFFF8CDC), fontSize = 20.sp)
                            },
                            onClick = {
                                overflowExpanded = false
                                onSettingsButtonClicked()
                            },
                            modifier = Modifier.height(48.dp),
                            contentPadding = PaddingValues(horizontal = 14.dp)
                        )
                    }
                }
            }'''
replace_once(old_button, new_button, "three-dot anchored dropdown")

# Keep the existing menu row helper out of the generated screen; the old
# full-screen profile drawer is no longer part of the interaction.
helper_start = source.find("@Composable\nprivate fun ProfileMenuRow(")
if helper_start >= 0:
    helper_end = source.find("\n@Composable\nprivate fun ProfileCover(", helper_start)
    if helper_end < 0:
        raise RuntimeError("Could not locate end of obsolete ProfileMenuRow helper")
    source = source[:helper_start] + source[helper_end + 1:]

if "showProfileMenu" in source or "DialogProperties(usePlatformDefaultWidth = false)" in source:
    raise RuntimeError("Legacy full-screen profile menu remains after overflow-menu conversion")
if "DropdownMenu(" not in source or "onSettingsButtonClicked()" not in source:
    raise RuntimeError("Profile overflow menu is not connected to Settings")

path.write_text(source, encoding="utf-8")
print("YAGODKA profile overflow menu installed: anchored ⋮ popup, Settings uses the existing navigation callback.")
