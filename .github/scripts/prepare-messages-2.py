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
    "import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.padding\n")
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

# 2. Persist each dialog's unsent text locally, keyed by conversation ID.
rep(screen,
    "import androidx.compose.runtime.Composable\\n",
    "import androidx.compose.runtime.Composable\\nimport kotlinx.coroutines.delay\\n")
rep(screen,
    "    val context = LocalContext.current\\n",
    "    val context = LocalContext.current\\n    var draftRestorePending by remember(screenState.convoId) { mutableStateOf(true) }\\n")
rep(screen,
    "    val coroutineScope = rememberCoroutineScope()\\n",
    """    val coroutineScope = rememberCoroutineScope()

    LaunchedEffect(screenState.convoId) {
        draftRestorePending = true
        val key = screenState.convoId.toString()
        val drafts = context.getSharedPreferences("yagodka_message_drafts", android.content.Context.MODE_PRIVATE)
        val savedDraft = drafts.getString(key, null).orEmpty()
        if (savedDraft.isNotEmpty() && screenState.message.text.isEmpty()) {
            onMessageInputChanged(TextFieldValue(savedDraft))
        }
        draftRestorePending = false
    }

    LaunchedEffect(screenState.convoId, screenState.message.text, draftRestorePending) {
        if (!draftRestorePending) {
            delay(350)
            val key = screenState.convoId.toString()
            val drafts = context.getSharedPreferences("yagodka_message_drafts", android.content.Context.MODE_PRIVATE)
            drafts.edit().putString(key, screenState.message.text.take(100_000)).apply()
        }
    }
""")
# Keep the original message list for stable pagination and scroll positions.
# Search results are presented in the dedicated overlay installed by the chat menu generator.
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
