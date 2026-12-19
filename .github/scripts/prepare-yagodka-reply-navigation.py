#!/usr/bin/env python3
"""Add a clear visual jump-to-original-message interaction for reply previews."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesList.kt"
path = root / relative
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one anchor, found {count}: {old[:100]!r}")
    source = source.replace(old, new, 1)

replace_once(
    "import kotlinx.coroutines.flow.distinctUntilChanged\n",
    "import kotlinx.coroutines.delay\nimport kotlinx.coroutines.flow.distinctUntilChanged\n"
)
replace_once(
    "    val scope = rememberCoroutineScope()\n",
    """    val scope = rememberCoroutineScope()
    var highlightedReplyCmId by remember { mutableStateOf<Long?>(null) }

    val requestScrollToMessage: (Long) -> Unit = { cmId ->
        highlightedReplyCmId = cmId
        onRequestScrollToCmId(cmId)
    }

    LaunchedEffect(highlightedReplyCmId) {
        if (highlightedReplyCmId != null) {
            delay(1_600)
            highlightedReplyCmId = null
        }
    }
"""
)
replace_once(
    """                        onRequestScrollToCmId(item.actionCmId!!)
""",
    """                        requestScrollToMessage(item.actionCmId!!)
"""
)
replace_once(
    """                    val backgroundColor by animateColorAsState(
                        targetValue = if (item.isSelected) {
                            MaterialTheme.colorScheme.primary.copy(alpha = 0.35f)
                        } else {
                            Color.Transparent
                        }
                    )
""",
    """                    val backgroundColor by animateColorAsState(
                        targetValue = when {
                            item.isSelected -> MaterialTheme.colorScheme.primary.copy(alpha = 0.35f)
                            highlightedReplyCmId == item.cmId -> MaterialTheme.colorScheme.primary.copy(alpha = 0.22f)
                            else -> Color.Transparent
                        },
                        label = "messageSelectionAndReplyTarget"
                    )
"""
)
reply_anchor = "onRequestScrollToCmId(item.replyCmId!!)"
reply_count = source.count(reply_anchor)
if reply_count != 2:
    raise RuntimeError(f"{relative}: expected both incoming/outgoing reply callbacks, found {reply_count}")
source = source.replace(reply_anchor, "requestScrollToMessage(item.replyCmId!!)")
# Both incoming and outgoing reply-preview callbacks are intentionally updated.
if source.count("requestScrollToMessage(item.replyCmId!!)") != 2:
    raise RuntimeError(f"{relative}: expected both incoming/outgoing reply callbacks to be connected")

path.write_text(source, encoding="utf-8")
print("Reply navigation enhanced: tapped previews and action references request a smooth jump and highlight the target message for 1.6 seconds.")
