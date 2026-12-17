#!/usr/bin/env python3
"""Yagodka NEXT Message Engine: local search and quick conversation filters."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def replace_once(path: str, old: str, new: str) -> None:
    target = root / path
    source = target.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected one patch anchor, found {count}: {old[:100]!r}")
    target.write_text(source.replace(old, new, 1), encoding="utf-8")

path = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"

replace_once(
    path,
    "import androidx.compose.material3.ExperimentalMaterial3Api\n",
    "import androidx.compose.material.icons.Icons\n"
    "import androidx.compose.material.icons.filled.Close\n"
    "import androidx.compose.material.icons.filled.Search\n"
    "import androidx.compose.material3.ExperimentalMaterial3Api\n"
    "import androidx.compose.material3.FilterChip\n"
    "import androidx.compose.material3.OutlinedTextField\n"
)

replace_once(
    path,
    "    val currentTheme = LocalThemeConfig.current\n",
    "    val currentTheme = LocalThemeConfig.current\n"
    "    var conversationSearch by remember { mutableStateOf(\"\") }\n"
    "    var conversationFilter by remember { mutableStateOf(0) }\n"
    "    val filteredConvos = remember(screenState.convos, conversationSearch, conversationFilter) {\n"
    "        val query = conversationSearch.trim()\n"
    "        buildImmutableList {\n"
    "            screenState.convos.values.filter { convo ->\n"
    "                val matchesQuery = query.isBlank() ||\n"
    "                    convo.title.contains(query, ignoreCase = true) ||\n"
    "                    convo.message.text.contains(query, ignoreCase = true)\n"
    "                val matchesFilter = when (conversationFilter) {\n"
    "                    1 -> convo.isUnread\n"
    "                    2 -> convo.isPinned\n"
    "                    else -> true\n"
    "                }\n"
    "                matchesQuery && matchesFilter\n"
    "            }.forEach { add(it) }\n"
    "        }\n"
    "    }\n"
)

replace_once(
    path,
    "                val showHorizontalProgressBar by remember(screenState) {\n",
    "                OutlinedTextField(\n"
    "                    value = conversationSearch,\n"
    "                    onValueChange = { conversationSearch = it },\n"
    "                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp),\n"
    "                    singleLine = true,\n"
    "                    placeholder = { Text(\"Поиск по диалогам и последним сообщениям\") },\n"
    "                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },\n"
    "                    trailingIcon = {\n"
    "                        if (conversationSearch.isNotEmpty()) {\n"
    "                            IconButton(onClick = { conversationSearch = \"\" }) {\n"
    "                                Icon(Icons.Default.Close, contentDescription = \"Очистить поиск\")\n"
    "                            }\n"
    "                        }\n"
    "                    }\n"
    "                )\n"
    "                androidx.compose.foundation.layout.Row(\n"
    "                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 2.dp),\n"
    "                    horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)\n"
    "                ) {\n"
    "                    FilterChip(selected = conversationFilter == 0, onClick = { conversationFilter = 0 }, label = { Text(\"Все\") })\n"
    "                    FilterChip(selected = conversationFilter == 1, onClick = { conversationFilter = 1 }, label = { Text(\"Непрочитанные\") })\n"
    "                    FilterChip(selected = conversationFilter == 2, onClick = { conversationFilter = 2 }, label = { Text(\"Закреплённые\") })\n"
    "                }\n"
    "                val showHorizontalProgressBar by remember(screenState) {\n"
)

replace_once(
    path,
    "                        convos = screenState.convos,\n",
    "                        convos = filteredConvos,\n"
)

replace_once(
    path,
    "                    if (screenState.convos.isEmpty()) {\n",
    "                    if (filteredConvos.values.isEmpty() && screenState.convos.isNotEmpty()) {\n"
    "                        Text(\n"
    "                            text = \"По заданным условиям диалоги не найдены\",\n"
    "                            modifier = Modifier.fillMaxWidth().padding(24.dp),\n"
    "                            color = MaterialTheme.colorScheme.onSurfaceVariant\n"
    "                        )\n"
    "                    }\n"
    "                    if (screenState.convos.isEmpty()) {\n"
)

print("Yagodka NEXT Message Engine: conversation search and unread/pinned quick filters applied.")
