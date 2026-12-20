#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{rel}: expected one anchor, found {n}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# 1) Friend request name and ID contrast.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
p = root / friends
s = p.read_text(encoding="utf-8")
s = s.replace(
"""                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }
                                        .joinToString(" ").ifBlank { "Пользователь VK" }
                                )""",
"""                                Text(
                                    listOf(first, last).filter { it.isNotBlank() }
                                        .joinToString(" ").ifBlank { "Пользователь VK" },
                                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurface,
                                    fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
                                )"""
)
s = s.replace(
"""                                    "VK ID: $id",
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall
""",
"""                                    "VK ID: $id",
                                    color = androidx.compose.material3.MaterialTheme.colorScheme.onSurfaceVariant,
                                    style = androidx.compose.material3.MaterialTheme.typography.bodySmall
"""
)
if "color = androidx.compose.material3.MaterialTheme.colorScheme.onSurface," not in s:
    raise RuntimeError("Friend request contrast patch did not apply")
p.write_text(s, encoding="utf-8")

# 2) Profile heading and nickname use explicit light theme colors.
profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
patch(profile,
"""Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)""",
"""Text("Моя страница", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onBackground)""")
patch(profile,
"""Text("Профиль VK", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)""",
"""Text("Профиль VK", style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant)""")
patch(profile,
"""                            overflow = TextOverflow.Ellipsis
                        )""",
"""                            overflow = TextOverflow.Ellipsis,
                            color = MaterialTheme.colorScheme.onBackground
                        )""")

# 3) Persistent YAGODKA privacy preferences.
patch("core/datastore/src/main/kotlin/dev/meloda/fast/datastore/SettingsKeys.kt",
'    const val KEY_GENERAL = "general"\n',
'    const val KEY_YAGODKA_PRIVACY = "yagodka_privacy"\n'
'    const val KEY_YAGODKA_UNREAD_MODE = "yagodka_unread_mode"\n'
'    const val DEFAULT_YAGODKA_UNREAD_MODE = false\n'
'    const val KEY_YAGODKA_NO_TYPING = "yagodka_no_typing"\n'
'    const val DEFAULT_YAGODKA_NO_TYPING = true\n'
'    const val KEY_GENERAL = "general"\n')
patch("core/datastore/src/main/kotlin/dev/meloda/fast/datastore/AppSettings.kt",
"    object General {\n",
"""    object YagodkaPrivacy {
        var unreadMode: Boolean
            get() = get(SettingsKeys.KEY_YAGODKA_UNREAD_MODE, SettingsKeys.DEFAULT_YAGODKA_UNREAD_MODE)
            set(value) = put(SettingsKeys.KEY_YAGODKA_UNREAD_MODE, value)
        var noTypingIndicator: Boolean
            get() = get(SettingsKeys.KEY_YAGODKA_NO_TYPING, SettingsKeys.DEFAULT_YAGODKA_NO_TYPING)
            set(value) = put(SettingsKeys.KEY_YAGODKA_NO_TYPING, value)
    }

    object General {
""")
patch("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
"        val generalTitle = SettingsItem.Title(\n",
"""        val yagodkaPrivacyTitle = SettingsItem.Title(
            key = SettingsKeys.KEY_YAGODKA_PRIVACY,
            title = UiText.Simple("Приватность Ягодки")
        )
        val yagodkaUnreadMode = SettingsItem.Switch(
            key = SettingsKeys.KEY_YAGODKA_UNREAD_MODE,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_UNREAD_MODE,
            title = UiText.Simple("Нечиталка"),
            text = UiText.Simple("Не отправлять отметку о прочтении при ручной команде «Прочитать».")
        )
        val yagodkaNoTyping = SettingsItem.Switch(
            key = SettingsKeys.KEY_YAGODKA_NO_TYPING,
            defaultValue = SettingsKeys.DEFAULT_YAGODKA_NO_TYPING,
            title = UiText.Simple("Неписалка"),
            text = UiText.Simple("Не показывать собеседнику индикатор набора текста, если он используется.")
        )
        val yagodkaPrivacyList = listOf(yagodkaPrivacyTitle, yagodkaUnreadMode, yagodkaNoTyping)

        val generalTitle = SettingsItem.Title(
""")
patch("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
"            generalList,\n            appearanceList,\n",
"            yagodkaPrivacyList,\n            generalList,\n            appearanceList,\n")
patch("feature/settings/src/main/kotlin/dev/meloda/fast/settings/SettingsViewModel.kt",
"        when (key) {\n            SettingsKeys.KEY_USE_CONTACT_NAMES -> {\n",
"""        when (key) {
            SettingsKeys.KEY_YAGODKA_UNREAD_MODE -> {
                AppSettings.YagodkaPrivacy.unreadMode =
                    newValue as? Boolean ?: SettingsKeys.DEFAULT_YAGODKA_UNREAD_MODE
            }
            SettingsKeys.KEY_YAGODKA_NO_TYPING -> {
                AppSettings.YagodkaPrivacy.noTypingIndicator =
                    newValue as? Boolean ?: SettingsKeys.DEFAULT_YAGODKA_NO_TYPING
            }
            SettingsKeys.KEY_USE_CONTACT_NAMES -> {
""")
patch("feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt",
"    private fun readMessage(message: VkMessage) {\n",
"    private fun readMessage(message: VkMessage) {\n        if (AppSettings.YagodkaPrivacy.unreadMode) return\n")

# 4) Settings categories become navigable folders with a dedicated detail page.
rel = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
p = root / rel
s = p.read_text(encoding="utf-8")
if "import androidx.compose.foundation.clickable\n" not in s:
    a = "import androidx.compose.foundation.combinedClickable\n"
    if s.count(a) != 1: raise RuntimeError("Settings clickable import anchor missing")
    s = s.replace(a, a + "import androidx.compose.foundation.clickable\n", 1)
a = '    var settingsSearch by rememberSaveable { mutableStateOf("") }\n'
if s.count(a) != 1: raise RuntimeError("Settings search state anchor missing")
s = s.replace(a, a + '    var openedSectionKey by rememberSaveable { mutableStateOf<String?>(null) }\n', 1)
a = """    }

    Scaffold(
        modifier = Modifier.fillMaxSize(),
"""
if s.count(a) != 1: raise RuntimeError("Settings selected folder anchor missing")
s = s.replace(a, """    }
    val openedSection = sections.firstOrNull { it.title?.key == openedSectionKey }

    Scaffold(
        modifier = Modifier.fillMaxSize(),
""", 1)
s = s.replace('                        text = stringResource(id = R.string.title_settings),\n',
'                        text = openedSection?.title?.title ?: stringResource(id = R.string.title_settings),\n', 1)
s = s.replace(
"""                    IconButton(onClick = { handleIntent(SettingsIntent.BackClick) }) {
""",
"""                    IconButton(onClick = {
                        if (openedSectionKey != null) openedSectionKey = null
                        else handleIntent(SettingsIntent.BackClick)
                    }) {
""", 1)
old = """            items(items = visibleSections) { section ->
                section.title?.takeIf { it.isVisible }?.let { title ->
                    Text(
                        text = title.title,
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(start = 20.dp, end = 16.dp, top = 20.dp, bottom = 10.dp),
                        color = SettingsReferencePalette.Accent,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.SemiBold
                    )
                }
                SettingsSectionCard(
                    items = section.items,
                    onClick = onSettingsItemClicked,
                    onLongClick = onSettingsItemLongClicked,
                    onChanged = onSettingsItemValueChanged
                )
            }
"""
new = """            if (openedSectionKey == null) {
                items(items = visibleSections) { section ->
                    SettingsFolderRow(
                        title = section.title?.title ?: "Дополнительно",
                        description = "Открыть параметры раздела",
                        onClick = { openedSectionKey = section.title?.key }
                    )
                }
            } else {
                item {
                    if (openedSection != null) {
                        SettingsSectionCard(
                            items = openedSection.items,
                            onClick = onSettingsItemClicked,
                            onLongClick = onSettingsItemLongClicked,
                            onChanged = onSettingsItemValueChanged
                        )
                    } else {
                        Text("Раздел не найден", color = SettingsReferencePalette.SecondaryText)
                    }
                }
            }
"""
if s.count(old) != 1: raise RuntimeError("Settings category rendering anchor missing")
s = s.replace(old, new, 1)
s = s.replace(
"""            item {
                SettingsSearchField(
                    value = settingsSearch,
                    onValueChange = { settingsSearch = it }
                )
            }
""",
"""            if (openedSectionKey == null) {
                item {
                    SettingsSearchField(
                        value = settingsSearch,
                        onValueChange = { settingsSearch = it }
                    )
                }
            }
""", 1)
s = s.replace("            if (visibleSections.isEmpty()) {",
              "            if (openedSectionKey == null && visibleSections.isEmpty()) {", 1)
folder = """
@Composable
private fun SettingsFolderRow(title: String, description: String, onClick: () -> Unit) {
    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(22.dp),
        color = SettingsReferencePalette.Card
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 18.dp, vertical = 18.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text("▣", color = SettingsReferencePalette.Accent, fontSize = 23.sp)
            Column(modifier = Modifier.weight(1f).padding(start = 15.dp)) {
                Text(title, color = SettingsReferencePalette.PrimaryText,
                    fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                Text(description, color = SettingsReferencePalette.SecondaryText, fontSize = 13.sp)
            }
            Text("›", color = SettingsReferencePalette.SecondaryText, fontSize = 27.sp)
        }
    }
}

"""
a = "@Composable\nprivate fun SettingsSearchField("
if s.count(a) != 1: raise RuntimeError("Settings folder composable anchor missing")
s = s.replace(a, folder + a, 1)
p.write_text(s, encoding="utf-8")
print("YAGODKA final feedback pass applied.")
