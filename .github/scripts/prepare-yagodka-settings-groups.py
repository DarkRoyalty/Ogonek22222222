#!/usr/bin/env python3
"""Install the YAGODKA NEXT settings catalog and dedicated category pages."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

# Add only the imports used by the category catalogue and grouped setting rows.
imports = [
    "import androidx.compose.foundation.clickable\n",
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.foundation.BorderStroke\n",
    "import androidx.compose.material3.HorizontalDivider\n",
    "import androidx.compose.material3.Surface\n",
    "import androidx.compose.ui.text.font.FontWeight\n",
]
anchor = "import androidx.compose.foundation.layout.Spacer\n"
if source.count(anchor) != 1:
    raise RuntimeError("SettingsScreen import anchor missing or ambiguous")
for imp in imports:
    if imp not in source:
        source = source.replace(anchor, anchor + imp, 1)
        anchor = imp

dp_import = "import androidx.compose.ui.unit.dp\n"
if dp_import not in source:
    source = source.replace("import androidx.compose.ui.Modifier\n", "import androidx.compose.ui.Modifier\n" + dp_import, 1)

# Existing settings are grouped by their real UiItem.Title markers. No setting
# values or handlers are recreated: all controls keep the original intents.
state_anchor = "    val themeConfig = LocalThemeConfig.current\n"
if source.count(state_anchor) != 1:
    raise RuntimeError("SettingsScreen theme state anchor missing or ambiguous")
state = r'''    var selectedSectionKey by remember { mutableStateOf<String?>(null) }
    val settingsSections = remember(screenState.settings) {
        val sections = mutableListOf<SettingsSection>()
        var currentTitle: UiItem.Title? = null
        var currentItems = mutableListOf<UiItem>()
        screenState.settings.forEach { item ->
            if (item is UiItem.Title) {
                if (currentTitle != null || currentItems.isNotEmpty()) {
                    sections += SettingsSection(currentTitle, currentItems.toList())
                }
                currentTitle = item
                currentItems = mutableListOf()
            } else {
                currentItems += item
            }
        }
        if (currentTitle != null || currentItems.isNotEmpty()) {
            sections += SettingsSection(currentTitle, currentItems.toList())
        }
        sections
    }
    val selectedSection = settingsSections.firstOrNull { it.title?.key == selectedSectionKey }
    val visibleSections = remember(settingsSections, settingsSearch) {
        val query = settingsSearch.trim()
        settingsSections.filter { section ->
            val visibleItems = section.items.filter(::settingsItemVisible)
            visibleItems.isNotEmpty() && (
                query.isBlank() ||
                    section.title?.title?.contains(query, ignoreCase = true) == true ||
                    visibleItems.any { settingsItemMatches(it, query) }
                )
        }
    }
    val selectedSettings = remember(selectedSection, settingsSearch) {
        selectedSection?.items
            ?.filter(::settingsItemVisible)
            ?.filter {
                val query = settingsSearch.trim()
                query.isBlank() ||
                    settingsSectionLabel(selectedSection.title?.key.orEmpty(), selectedSection.title?.title.orEmpty())
                        .contains(query, ignoreCase = true) ||
                    settingsItemMatches(it, query)
            }
            .orEmpty()
    }

'''
source = source.replace(state_anchor, state + state_anchor, 1)

# The main app bar becomes a real in-category navigation bar.
source = source.replace(
    "text = stringResource(id = R.string.title_settings),",
    "text = selectedSection?.title?.title ?: stringResource(id = R.string.title_settings),",
    1
)
back_anchor = "IconButton(onClick = { handleIntent(SettingsIntent.BackClick) }) {"
if source.count(back_anchor) != 1:
    raise RuntimeError("Settings back-button anchor missing or ambiguous")
source = source.replace(
    back_anchor,
    """IconButton(onClick = {
                        if (selectedSectionKey != null) selectedSectionKey = null
                        else handleIntent(SettingsIntent.BackClick)
                    }) {""",
    1
)
source = source.replace(
    'placeholder = { Text("Поиск по настройкам") },',
    'placeholder = { Text(if (selectedSectionKey == null) "Поиск по разделам и настройкам" else "Поиск в разделе") },',
    1
)

start_anchor = "            items(\n                items = visibleSettings,"
start = source.find(start_anchor)
if start < 0:
    # Compatibility fallback for the upstream screen before the search pass.
    start_anchor = "            items(\n                items = screenState.settings,"
    start = source.find(start_anchor)
end_anchor = """            item {
                Spacer(modifier = Modifier.navigationBarsPadding())
            }"""
end = source.find(end_anchor, start)
if start < 0 or end < 0:
    raise RuntimeError("Settings list rendering block could not be located")

replacement = r'''            if (selectedSectionKey == null) {
                items(items = visibleSections, key = { it.title?.key ?: "settings-uncategorized" }) { section ->
                    SettingsCategoryCard(
                        section = section,
                        onClick = { section.title?.key?.let { selectedSectionKey = it } }
                    )
                }
            } else if (selectedSection != null) {
                item {
                    Text(
                        text = settingsSectionDescription(selectedSection.title?.key.orEmpty()),
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp),
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
                item {
                    Surface(
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp),
                        shape = RoundedCornerShape(22.dp),
                        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.62f),
                        contentColor = MaterialTheme.colorScheme.onSurface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f))
                    ) {
                        Column {
                            selectedSettings.forEachIndexed { index, item ->
                                SettingsRow(
                                    item = item,
                                    onClick = onSettingsItemClicked,
                                    onLongClick = onSettingsItemLongClicked,
                                    onChanged = onSettingsItemValueChanged
                                )
                                if (index != selectedSettings.lastIndex) {
                                    HorizontalDivider(
                                        modifier = Modifier.padding(horizontal = 16.dp),
                                        color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f)
                                    )
                                }
                            }
                        }
                    }
                }
            }

'''
source = source[:start] + replacement + source[end:]

source += r'''

private data class SettingsSection(
    val title: UiItem.Title?,
    val items: List<UiItem>
)

private fun settingsItemVisible(item: UiItem): Boolean = when (item) {
    is UiItem.Title -> item.isVisible
    is UiItem.TitleText -> item.isVisible
    is UiItem.Switch -> item.isVisible
    is UiItem.TextField -> item.isVisible
    is UiItem.List<*> -> item.isVisible
}

private fun settingsItemMatches(item: UiItem, query: String): Boolean {
    val searchable = when (item) {
        is UiItem.Title -> listOf(item.title, item.key)
        is UiItem.TitleText -> listOfNotNull(item.title, item.text, item.key)
        is UiItem.Switch -> listOfNotNull(item.title, item.text, item.key)
        is UiItem.TextField -> listOfNotNull(item.title, item.text, item.key, item.fieldText)
        is UiItem.List<*> -> listOfNotNull(item.title, item.text, item.key) + item.titles
    }
    return searchable.any { it.contains(query, ignoreCase = true) }
}

private fun settingsSectionLabel(key: String, fallback: String): String = when (key) {
    "account" -> "АККАУНТ"
    "general" -> "ОБЩИЕ НАСТРОЙКИ"
    "appearance" -> "ОФОРМЛЕНИЕ"
    "features" -> "ФУНКЦИИ"
    "activity" -> "ПРИВАТНОСТЬ И УВЕДОМЛЕНИЯ"
    "experimental" -> "СИСТЕМА"
    "debug" -> "ДЛЯ РАЗРАБОТЧИКОВ"
    else -> fallback.uppercase()
}

private fun settingsCountLabel(count: Int): String {
    val lastTwo = count % 100
    val last = count % 10
    return when {
        lastTwo in 11..14 -> "$count настроек"
        last == 1 -> "$count настройка"
        last in 2..4 -> "$count настройки"
        else -> "$count настроек"
    }
}

private fun settingsSectionDescription(key: String): String = when (key) {
    "account" -> "Управление подключённым аккаунтом VK."
    "general" -> "Поведение приложения, интерфейс сообщений и быстрые действия."
    "appearance" -> "Настройка внешнего вида и отображения приложения."
    "features" -> "Дополнительные инструменты и персональные функции."
    "activity" -> "Настройки видимости, приватности и активности."
    "experimental" -> "Фоновые процессы и дополнительные возможности."
    "debug" -> "Служебные инструменты и диагностика приложения."
    else -> "Параметры этого раздела."
}

@Composable
private fun SettingsCategoryCard(
    section: SettingsSection,
    onClick: () -> Unit
) {
    val title = section.title ?: return
    val count = section.items.count(::settingsItemVisible)
    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 6.dp)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(22.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.72f),
        contentColor = MaterialTheme.colorScheme.onSurface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.46f))
    ) {
        Column(
            modifier = Modifier.padding(horizontal = 18.dp, vertical = 17.dp),
            verticalArrangement = Arrangement.spacedBy(5.dp)
        ) {
            Text(
                text = settingsSectionLabel(title.key, title.title),
                color = MaterialTheme.colorScheme.primary,
                style = MaterialTheme.typography.labelLarge,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = settingsSectionDescription(title.key),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall
            )
            Text(
                text = settingsCountLabel(count),
                color = MaterialTheme.colorScheme.onSurface,
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}

@Composable
private fun SettingsRow(
    item: UiItem,
    onClick: (String) -> Unit,
    onLongClick: (String) -> Unit,
    onChanged: (String, Any?) -> Unit
) {
    when (item) {
        is UiItem.Title -> Unit
        is UiItem.TitleText -> TitleTextItem(item = item, onClick = onClick, onLongClick = onLongClick)
        is UiItem.Switch -> SwitchItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.TextField -> TextFieldItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
        is UiItem.List<*> -> ListItem(
            item = item,
            onClick = { onClick(item.key) },
            onLongClick = { onLongClick(item.key) },
            onChanged = { onChanged(item.key, it) }
        )
    }
}
'''

path.write_text(source, encoding="utf-8")

generated = path.read_text(encoding="utf-8")
for token in ["settingsSections", "SettingsSection", "SettingsCategoryCard", "SettingsRow", "selectedSectionKey"]:
    if token not in generated:
        raise RuntimeError("Settings category navigation contract missing: " + token)
print("YAGODKA NEXT settings now use a category catalog and separate live settings pages.")
