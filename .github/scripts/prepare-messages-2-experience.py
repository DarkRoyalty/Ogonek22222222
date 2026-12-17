#!/usr/bin/env python3
"""YAGODKA Messages 2.0: real peer presence and calendar date separators."""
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

# Carry the original VK Unix timestamp into the presentation item. The UI
# mapper already owns the source VkMessage, so no timestamp is inferred.
model = "core/ui/src/main/kotlin/dev/meloda/fast/ui/model/vk/MessageUiItem.kt"
rep(model, '        val date: String,\n', '        val date: String,\n        val timestamp: Long,\n')

mapper = "core/domain/src/main/kotlin/dev/meloda/fast/domain/util/MessageUiMapper.kt"
rep(mapper, '        date = extractDate(),\n', '        date = extractDate(),\n        timestamp = date.toLong(),\n')

# Render a compact date chip at day boundaries in the reverse-chronological
# message list. A separator is inserted only when adjacent real messages
# carry different local calendar dates.
messages_list = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt"
rep(messages_list,
    "import androidx.compose.animation.animateColorAsState\n",
    "import androidx.compose.animation.animateColorAsState\nimport androidx.compose.animation.core.tween\n")
rep(messages_list,
    "import androidx.compose.foundation.lazy.items\n",
    "import androidx.compose.foundation.lazy.items\nimport androidx.compose.foundation.lazy.itemsIndexed\n")
rep(messages_list,
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\n")
# Give newly inserted and newly composed message rows a restrained fade.
list_path = root / messages_list
list_source = list_path.read_text(encoding="utf-8")
fade_anchor = "fadeInSpec = null,\\n" + "                                                fadeOutSpec = null"
if list_source.count("fadeInSpec = null,") != 3:
    raise RuntimeError("MessagesList: expected three existing item animation anchors")
list_source = list_source.replace("fadeInSpec = null,", "fadeInSpec = tween(180),")
list_source = list_source.replace("fadeOutSpec = null", "fadeOutSpec = tween(120)")
list_path.write_text(list_source, encoding="utf-8")

rep(messages_list,
    "import androidx.compose.foundation.layout.padding\n",
    "import androidx.compose.foundation.layout.padding\n")
rep(messages_list,
    "import androidx.compose.material3.Surface\n",
    "import androidx.compose.material3.Surface\nimport androidx.compose.material3.Text\n")
rep(messages_list,
    "import androidx.compose.ui.unit.dp\n",
    "import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.text.font.FontWeight\n")
rep(messages_list,
    "import kotlinx.coroutines.flow.distinctUntilChanged\n",
    "import kotlinx.coroutines.flow.distinctUntilChanged\nimport java.time.Instant\nimport java.time.LocalDate\nimport java.time.ZoneId\nimport java.time.format.DateTimeFormatter\nimport java.util.Locale\n")
rep(messages_list,
    "        items(\n            items = uiMessages.values,\n",
    "        itemsIndexed(\n            items = uiMessages.values,\n")
rep(messages_list,
    "        ) { item ->\n            when (item) {\n",
    """        ) { index, item ->
            when (item) {
""")
# The separator is rendered in the message branch immediately before the
# older message. Action messages remain untouched.
rep(messages_list,
    """                is MessageUiItem.Message -> {
                    val backgroundColor by animateColorAsState(
""",
    """                is MessageUiItem.Message -> {
                    val previousMessage = uiMessages.values
                        .take(index)
                        .lastOrNull { it is MessageUiItem.Message } as? MessageUiItem.Message
                    val showDateSeparator = previousMessage != null &&
                        LocalDate.ofInstant(
                            Instant.ofEpochSecond(previousMessage.timestamp),
                            ZoneId.systemDefault()
                        ) != LocalDate.ofInstant(
                            Instant.ofEpochSecond(item.timestamp),
                            ZoneId.systemDefault()
                        )

                    Column {
                        if (showDateSeparator) {
                            MessageDateSeparator(timestamp = item.timestamp)
                        }

                    val backgroundColor by animateColorAsState(
""")
# Close the wrapper Column after the existing message Surface branch.
rep(messages_list,
    """                    }
                }
            }
        }

        item {
            AnimatedVisibility(isPaginating) {
""",
    """                    }
                    }
                }
            }
        }

        item {
            AnimatedVisibility(isPaginating) {
""")

# Add a date chip implementation at file end. It uses device-local calendar
# dates and never alters the underlying message ordering.
with open(root / messages_list, "a", encoding="utf-8") as stream:
    stream.write("""

@Composable
private fun MessageDateSeparator(timestamp: Long) {
    val date = remember(timestamp) {
        LocalDate.ofInstant(Instant.ofEpochSecond(timestamp), ZoneId.systemDefault())
    }
    val today = LocalDate.now()
    val label = remember(date, today) {
        when (date) {
            today -> "Сегодня"
            today.minusDays(1) -> "Вчера"
            else -> date.format(DateTimeFormatter.ofPattern("d MMMM yyyy", Locale("ru")))
        }
    }

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 10.dp),
        horizontalArrangement = androidx.compose.foundation.layout.Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Surface(
            color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.92f),
            shape = androidx.compose.foundation.shape.RoundedCornerShape(50)
        ) {
            Text(
                text = label,
                modifier = Modifier.padding(horizontal = 14.dp, vertical = 6.dp),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}
""")

# The peer header receives online presence directly from the loaded VK user.
screen = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryScreen.kt"
rep(screen,
    "import dev.meloda.fast.model.api.domain.VkMessage\n",
    "import dev.meloda.fast.model.api.domain.VkMessage\nimport dev.meloda.fast.model.api.domain.OnlineStatus\n")
rep(screen,
    "    val theme = LocalThemeConfig.current\n",
    """    val theme = LocalThemeConfig.current
    val peerUser = screenState.convo.user
    val peerOnline = peerUser?.onlineStatus?.isOnline() == true
    val peerPresenceLabel = when (val status = peerUser?.onlineStatus) {
        is OnlineStatus.Online -> "В сети"
        is OnlineStatus.OnlineMobile -> "В сети с телефона"
        OnlineStatus.Recently -> "Был(а) недавно"
        OnlineStatus.LastWeek -> "Был(а) на этой неделе"
        OnlineStatus.LastMonth -> "Был(а) в этом месяце"
        OnlineStatus.Offline -> peerUser?.lastSeenStatus ?: "Не в сети"
        null -> null
    }
""")
rep(screen,
    "                title = topBarTitle,\n",
    "                title = topBarTitle,\n                presenceLabel = peerPresenceLabel,\n                isPeerOnline = peerOnline,\n")

topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
rep(topbar,
    "import androidx.compose.foundation.layout.Row\n",
    "import androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Column\n")
rep(topbar,
    "    title: String,\n",
    "    title: String,\n    presenceLabel: String? = null,\n    isPeerOnline: Boolean = false,\n")
rep(topbar,
    """                Text(
                    modifier = Modifier.animateContentSize(),
                    text = title,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.headlineSmall
                )
""",
    """                Column(modifier = Modifier.animateContentSize()) {
                    Text(
                        text = title,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium
                    )
                    AnimatedVisibility(
                        visible = presenceLabel != null && !isMessagesSelecting && !isEditing
                    ) {
                        Text(
                            text = (if (isPeerOnline) "● " else "") + presenceLabel.orEmpty(),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.labelSmall,
                            color = if (isPeerOnline) Color(0xFF45B879)
                            else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
""")

container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
rep(container,
    "    title: String,\n",
    "    title: String,\n    presenceLabel: String? = null,\n    isPeerOnline: Boolean = false,\n")
rep(container,
    "            title = title,\n",
    "            title = title,\n            presenceLabel = presenceLabel,\n            isPeerOnline = isPeerOnline,\n")

print("Messages 2.0 presence header and real-timestamp date separators installed.")
