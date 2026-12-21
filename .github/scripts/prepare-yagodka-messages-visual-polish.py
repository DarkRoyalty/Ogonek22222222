#!/usr/bin/env python3
"""Finish the YAGODKA NEXT conversation-list and chat-toolbar visual pass."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
topbar_path = root / topbar
topbar_source = topbar_path.read_text(encoding="utf-8")
if "import dev.meloda.fast.ui.components.YagodkaActionChip\n" not in topbar_source:
    anchor = "import androidx.compose.material3.TextButton\n"
    if topbar_source.count(anchor) != 1:
        raise RuntimeError(f"{topbar}: shared action-chip import anchor missing or ambiguous")
    topbar_source = topbar_source.replace(
        anchor,
        anchor + "import dev.meloda.fast.ui.components.YagodkaActionChip\n",
        1
    )
search_button = '''                TextButton(onClick = onSearchClicked) {
                    Text("Поиск", color = Color(0xFFFF8EAC))
                }
'''
search_chip = '''                YagodkaActionChip(
                    text = "⌕  Поиск",
                    onClick = onSearchClicked
                )
'''
if topbar_source.count(search_button) != 1:
    raise RuntimeError(f"{topbar}: search action anchor missing or ambiguous")
topbar_source = topbar_source.replace(search_button, search_chip, 1)
topbar_path.write_text(topbar_source, encoding="utf-8")

container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
container_path = root / container
container_source = container_path.read_text(encoding="utf-8")
if "import androidx.compose.material3.MaterialTheme\n" not in container_source:
    import_anchor = "import androidx.compose.material3.LinearProgressIndicator\n"
    if container_source.count(import_anchor) != 1:
        raise RuntimeError(f"{container}: MaterialTheme import anchor missing or ambiguous")
    container_source = container_source.replace(
        import_anchor,
        import_anchor + "import androidx.compose.material3.MaterialTheme\n",
        1
    )
# The search field is already present from Messages 2.0. Give it a clearer branded result strip.
result_anchor = '''                text = if (searchQuery.isBlank()) {
                    "Поиск выполняется по уже загруженной истории"
                } else {
                    "Найдено сообщений: " + searchResultCount
                },
'''
result_replacement = '''                text = if (searchQuery.isBlank()) {
                    "ПОИСК ПО ЗАГРУЖЕННОЙ ИСТОРИИ"
                } else {
                    "НАЙДЕНО СООБЩЕНИЙ  ·  " + searchResultCount
                },
'''
if container_source.count(result_anchor) != 1:
    raise RuntimeError(f"{container}: search result label anchor missing or ambiguous")
container_source = container_source.replace(result_anchor, result_replacement, 1)

# Compact the search controls and result counter. Search matches are rendered
# from the filtered message list, whose bubbles receive compact spacing from
# prepare-messages-2-ui.py.
search_row_anchor = "modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),"
search_row_compact = "modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp),"
if container_source.count(search_row_anchor) != 1:
    raise RuntimeError(f"{container}: search row spacing anchor missing or ambiguous")
container_source = container_source.replace(search_row_anchor, search_row_compact, 1)

result_text_anchor = """                modifier = Modifier.fillMaxWidth().padding(start = 18.dp, end = 18.dp, bottom = 8.dp),
                color = Color(0xFFFF8EAC)
"""
result_text_compact = """                modifier = Modifier.fillMaxWidth().padding(start = 12.dp, end = 12.dp, bottom = 4.dp),
                color = Color(0xFFFF8EAC),
                style = MaterialTheme.typography.labelSmall,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
"""
if container_source.count(result_text_anchor) != 1:
    raise RuntimeError(f"{container}: search result counter style anchor missing or ambiguous")
container_source = container_source.replace(result_text_anchor, result_text_compact, 1)
container_path.write_text(container_source, encoding="utf-8")

# Make the conversation title area use the local alias and metadata already installed
# by the organizer while retaining the original VK title as the fallback.
convo_item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
convo_path = root / convo_item
convo_source = convo_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.border\n" not in convo_source:
    border_import_anchor = "import androidx.compose.foundation.background\n"
    if convo_source.count(border_import_anchor) != 1:
        raise RuntimeError(f"{convo_item}: card border import anchor missing or ambiguous")
    convo_source = convo_source.replace(
        border_import_anchor,
        border_import_anchor + "import androidx.compose.foundation.border\\n",
        1
    )
card_modifier_anchor = """        modifier = modifier
            .fillMaxWidth()
            .combinedClickable(
"""
card_modifier_replacement = """        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(22.dp))
            .background(MaterialTheme.colorScheme.surface.copy(alpha = 0.70f))
            .border(
                1.dp,
                MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f),
                RoundedCornerShape(22.dp)
            )
            .combinedClickable(
"""
if convo_source.count(card_modifier_anchor) != 1:
    raise RuntimeError(f"{convo_item}: conversation card modifier anchor missing or ambiguous")
convo_source = convo_source.replace(card_modifier_anchor, card_modifier_replacement, 1)
unread_surface_anchor = ".background(MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp))"
unread_surface_replacement = """.background(
                        if (convo.isUnread) MaterialTheme.colorScheme.primary.copy(alpha = 0.10f)
                        else MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp)
                    )"""
if convo_source.count(unread_surface_anchor) != 1:
    raise RuntimeError(f"{convo_item}: unread card surface anchor missing or ambiguous")
convo_source = convo_source.replace(unread_surface_anchor, unread_surface_replacement, 1)

title_anchor = '''                        text = localMeta?.alias?.takeIf { it.isNotBlank() } ?: convo.title,
                        minLines = 1,
                        maxLines = maxLines,
                        style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),
'''
title_replacement = '''                        text = localMeta?.alias?.takeIf { it.isNotBlank() } ?: convo.title,
                        minLines = 1,
                        maxLines = maxLines,
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
'''
if convo_source.count(title_anchor) != 1:
    raise RuntimeError(f"{convo_item}: branded conversation title anchor missing or ambiguous")
convo_source = convo_source.replace(title_anchor, title_replacement, 1)
convo_path.write_text(convo_source, encoding="utf-8")

print("YAGODKA NEXT conversation polish applied: shared action chip, compact branded search results, glass conversation cards and clearer titles.")
