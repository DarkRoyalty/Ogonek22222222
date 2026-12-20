#!/usr/bin/env python3
"""Build grouped YAGODKA NEXT settings sections with branded cards."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
settings = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
source = settings.read_text(encoding="utf-8")

imports = [
    "import androidx.compose.foundation.layout.Arrangement\n",
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.material3.HorizontalDivider\n",
    "import androidx.compose.material3.Surface\n",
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

start_anchor = "            items(\n                items = screenState.settings,"
start = source.find(start_anchor)
end_anchor = """            item {
                Spacer(modifier = Modifier.navigationBarsPadding())
            }"""
end = source.find(end_anchor, start)
if start < 0 or end < 0:
    raise RuntimeError("Settings list rendering block could not be located")

replacement = """            items(
                items = settingsSections,
                key = { section -> section.title?.key ?: section.items.firstOrNull()?.key ?: "settings-empty" },
                contentType = { "settings-section" }
            ) { section ->
                if (section.title?.isVisible != false || section.items.any { settingsItemVisible(it) }) {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp, vertical = 7.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        section.title?.let { title ->
                            TitleItem(item = title)
                        }
                        val visibleItems = section.items.filter(::settingsItemVisible)
                        if (visibleItems.isNotEmpty()) {
                            Surface(
                                modifier = Modifier.fillMaxWidth(),
                                shape = RoundedCornerShape(22.dp),
                                color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.62f),
                                contentColor = MaterialTheme.colorScheme.onSurface,
                                border = androidx.compose.foundation.BorderStroke(
                                    1.dp,
                                    MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f)
                                )
                            ) {
                                Column {
                                    visibleItems.forEachIndexed { index, item ->
                                        SettingsRow(
                                            item = item,
                                            onClick = onSettingsItemClicked,
                                            onLongClick = onSettingsItemLongClicked,
                                            onChanged = onSettingsItemValueChanged
                                        )
                                        if (index != visibleItems.lastIndex) {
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
                }
            }

"""
source = source[:start] + replacement + source[end:]

# Build section groups from the existing real settings model. Every switch,
# list and click action still goes through the original SettingsIntent handlers.
needle = "    val themeConfig = LocalThemeConfig.current\n"
if source.count(needle) != 1:
    raise RuntimeError("SettingsScreen theme state anchor missing or ambiguous")
source = source.replace(needle, """    val settingsSections = remember(screenState.settings) {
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

    val themeConfig = LocalThemeConfig.current
""", 1)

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

@Composable
private fun SettingsRow(
    item: UiItem,
    onClick: (String) -> Unit,
    onLongClick: (String) -> Unit,
    onChanged: (String, Any?) -> Unit
) {
    when (item) {
        is UiItem.Title -> Unit
        is UiItem.TitleText -> TitleTextItem(
            item = item,
            onClick = onClick,
            onLongClick = onLongClick
        )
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
settings.write_text(source, encoding="utf-8")

title_path = root / "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/item/TitleItem.kt"
title_path.write_text(r'''package dev.meloda.fast.settings.presentation.item

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import dev.meloda.fast.settings.model.UiItem

@Composable
fun TitleItem(
    item: UiItem.Title,
    modifier: Modifier = Modifier
) {
    if (!item.isVisible) return

    Row(
        modifier = modifier.padding(start = 4.dp, top = 7.dp, bottom = 1.dp),
    ) {
        Box(
            modifier = Modifier
                .width(3.dp)
                .height(17.dp)
                .clip(CircleShape)
                .background(MaterialTheme.colorScheme.primary)
        )
        Text(
            text = settingsSectionLabel(item.key, item.title),
            modifier = Modifier.padding(start = 9.dp),
            style = MaterialTheme.typography.labelLarge,
            color = MaterialTheme.colorScheme.primary,
            fontWeight = FontWeight.Bold,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
    }
}

private fun settingsSectionLabel(key: String, fallback: String): String = when (key) {
    "appearance" -> "ОФОРМЛЕНИЕ"
    "general" -> "СООБЩЕНИЯ И ИНТЕРФЕЙС"
    "features" -> "ДОПОЛНИТЕЛЬНЫЕ ФУНКЦИИ"
    "activity" -> "ПРИВАТНОСТЬ И УВЕДОМЛЕНИЯ"
    "experimental" -> "СИСТЕМА"
    "debug" -> "ДЛЯ РАЗРАБОТЧИКОВ"
    "account" -> "АККАУНТ"
    else -> fallback.uppercase()
}
''', encoding="utf-8")

# A lightweight source-level contract check prevents silently reverting to
# the old ungrouped LazyColumn during future generator changes.
generated = settings.read_text(encoding="utf-8")
for token in ["settingsSections", "SettingsSection", "SettingsRow", "HorizontalDivider", "surfaceVariant.copy(alpha = 0.62f)"]:
    if token not in generated:
        raise RuntimeError("Grouped settings contract missing: " + token)
print("YAGODKA NEXT settings are grouped into branded cards with real existing controls.")
