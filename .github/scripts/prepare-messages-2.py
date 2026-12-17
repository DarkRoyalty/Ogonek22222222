#!/usr/bin/env python3
"""Messages 2.0: in-chat search, per-dialog drafts and upgraded search affordances."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def rep(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# 1. Add a first-class search action to the existing chat toolbar.
topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
rep(topbar,
    "import androidx.compose.material3.Text\n",
    "import androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\n")
rep(topbar,
    "    onRefresh: () -> Unit = {},\n",
    "    onRefresh: () -> Unit = {},\n    onSearchClicked: () -> Unit = {},\n")
rep(topbar,
    "            } else {\n                val dropDownItems = mutableListOf<@Composable () -> Unit>()\n",
    """            } else {
                TextButton(onClick = onSearchClicked) {
                    Text("Поиск", color = Color(0xFFFF8EAC))
                }
                val dropDownItems = mutableListOf<@Composable () -> Unit>()
""")

# 2. Render the search field in the same top-bar stack as pinned-message context.
container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
rep(container,
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.weight\n")
rep(container,
    "import androidx.compose.material3.LinearProgressIndicator\n",
    "import androidx.compose.material3.LinearProgressIndicator\nimport androidx.compose.material3.OutlinedTextField\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\n")
rep(container,
    "import androidx.compose.ui.Modifier\n",
    "import androidx.compose.ui.Modifier\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.unit.dp\n")
rep(container,
    "    onRefresh: () -> Unit = {},\n",
    """    onRefresh: () -> Unit = {},
    onSearchClicked: () -> Unit = {},
    showSearchField: Boolean = false,
    searchQuery: String = "",
    searchResultCount: Int = 0,
    onSearchQueryChanged: (String) -> Unit = {},
    onSearchCloseClicked: () -> Unit = {},
""")
rep(container,
    "            onRefresh = onRefresh,\n",
    "            onRefresh = onRefresh,\n            onSearchClicked = onSearchClicked,\n")
rep(container,
    """            HorizontalDivider()
        }
    }
}
""",
    """            HorizontalDivider()
        }

        if (showSearchField) {
            Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = onSearchQueryChanged,
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                    label = { Text("Поиск по истории") },
                    placeholder = { Text("Текст или имя отправителя") }
                )
                TextButton(onClick = onSearchCloseClicked) {
                    Text("Закрыть")
                }
            }
            Text(
                text = if (searchQuery.isBlank()) {
                    "Поиск выполняется по уже загруженной истории"
                } else {
                    "Найдено сообщений: " + searchResultCount
                },
                modifier = Modifier.fillMaxWidth().padding(start = 18.dp, end = 18.dp, bottom = 8.dp),
                color = Color(0xFFFF8EAC)
            )
            HorizontalDivider()
        }
    }
}
""")

# 3. Search loaded messages without changing VK pagination, selection, or message actions.
screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
rep(screen,
    "import androidx.compose.material3.MaterialTheme\n",
    "import androidx.compose.material3.MaterialTheme\n")
rep(screen,
    "import dev.meloda.fast.common.emptyImmutableList\n",
    "import dev.meloda.fast.common.emptyImmutableList\nimport dev.meloda.fast.common.buildImmutableList\n")
rep(screen,
    "    val hazeState = remember { HazeState(true) }\n",
    """    val hazeState = remember { HazeState(true) }
    var searchVisible by remember(screenState.convoId) { mutableStateOf(false) }
    var messageSearchQuery by remember(screenState.convoId) { mutableStateOf("") }
    val filteredUiMessages = remember(uiMessages, messageSearchQuery) {
        if (messageSearchQuery.isBlank()) {
            uiMessages
        } else {
            val query = messageSearchQuery.trim()
            buildImmutableList {
                uiMessages.values.filter { item ->
                    when (item) {
                        is MessageUiItem.Message ->
                            item.name.contains(query, ignoreCase = true) ||
                                item.text?.text?.contains(query, ignoreCase = true) == true
                        is MessageUiItem.ActionMessage ->
                            item.text.text.contains(query, ignoreCase = true)
                    }
                }.forEach { add(it) }
            }
        }
    }
    val searchResultCount = remember(filteredUiMessages, messageSearchQuery) {
        if (messageSearchQuery.isBlank()) 0
        else filteredUiMessages.values.count { it is MessageUiItem.Message }
    }

    // Drafts are local to this device and isolated by VK peer ID.
    var draftRestored by remember(screenState.convoId) { mutableStateOf(false) }
    var draftRestorePending by remember(screenState.convoId) { mutableStateOf(false) }
    val draftPreferences = remember(context) {
        context.getSharedPreferences("yagodka_message_drafts", android.content.Context.MODE_PRIVATE)
    }
    LaunchedEffect(screenState.convoId, screenState.isLoading) {
        if (screenState.convoId > 0 && !screenState.isLoading && !draftRestored && screenState.editCmId == null) {
            val draftKey = UserConfig.userId.toString() + "_" + screenState.convoId
            val draft = draftPreferences.getString(draftKey, null)
            if (!draft.isNullOrBlank() && screenState.message.text.isBlank()) {
                draftRestorePending = true
                onMessageInputChanged(TextFieldValue(draft))
            }
            draftRestored = true
        }
    }
    LaunchedEffect(screenState.convoId, screenState.message.text, screenState.editCmId, draftRestored, draftRestorePending) {
        if (draftRestorePending && screenState.message.text.isBlank()) return@LaunchedEffect
        if (draftRestorePending && screenState.message.text.isNotBlank()) draftRestorePending = false
        if (draftRestored && screenState.convoId > 0 && screenState.editCmId == null) {
            val key = UserConfig.userId.toString() + "_" + screenState.convoId
            if (screenState.message.text.isBlank()) {
                draftPreferences.edit().remove(key).apply()
            } else {
                draftPreferences.edit().putString(key, screenState.message.text.take(100_000)).apply()
            }
        }
    }
""")
rep(screen,
    "                onRefresh = onRefresh,\n",
    """                onRefresh = onRefresh,
                onSearchClicked = {
                    if (searchVisible) {
                        searchVisible = false
                        messageSearchQuery = ""
                    } else {
                        searchVisible = true
                    }
                },
                showSearchField = searchVisible,
                searchQuery = messageSearchQuery,
                searchResultCount = searchResultCount,
                onSearchQueryChanged = { messageSearchQuery = it },
                onSearchCloseClicked = {
                    messageSearchQuery = ""
                    searchVisible = false
                },
""")
rep(screen,
    "                uiMessages = uiMessages,\n",
    "                uiMessages = filteredUiMessages,\n")
rep(screen,
    "                    val index = uiMessages.values.indexOfMessageByCmId(cmId)\n",
    "                    val index = filteredUiMessages.values.indexOfMessageByCmId(cmId)\n")
rep(screen,
    """            when {
                screenState.isLoading && messages.values.isEmpty() -> {
""",
    """            if (searchVisible && messageSearchQuery.isNotBlank() && filteredUiMessages.values.isEmpty()) {
                androidx.compose.material3.Surface(
                    modifier = Modifier.align(Alignment.Center).padding(24.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    shape = androidx.compose.foundation.shape.RoundedCornerShape(20.dp)
                ) {
                    androidx.compose.material3.Text(
                        "В загруженной истории совпадений нет. Попробуй другой запрос или загрузи более ранние сообщения.",
                        modifier = Modifier.padding(18.dp),
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            when {
                screenState.isLoading && messages.values.isEmpty() -> {
""")

# 4. Ensure search closes cleanly on back without interfering with selection/edit back handling.
rep(screen,
    """    BackHandler(
        enabled = selectedMessages.isNotEmpty() || screenState.editCmId != null,
        onBack = onClose
    )
""",
    """    BackHandler(
        enabled = searchVisible,
        onBack = {
            searchVisible = false
            messageSearchQuery = ""
        }
    )
    BackHandler(
        enabled = !searchVisible && (selectedMessages.isNotEmpty() || screenState.editCmId != null),
        onBack = onClose
    )
""")

print("Messages 2.0 installed: in-chat search over loaded history, result count/empty state, back handling and per-dialog local drafts.")
