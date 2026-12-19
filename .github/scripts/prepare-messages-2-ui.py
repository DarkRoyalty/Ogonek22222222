#!/usr/bin/env python3
"""Yagodka Messages 2.0 visual pass: original plum/pink bubbles and reply panel."""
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

bubble = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"
rep(bubble,
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\n")
rep(bubble,
    "import androidx.compose.ui.graphics.Color\n",
    "import androidx.compose.ui.graphics.Color\nimport dev.meloda.fast.ui.components.YagodkaDesignTokens\n")
rep(bubble,
    """                        .background(colors.container)
""",
    """                        .background(colors.container)
                        .then(
                            if (isOut) Modifier else Modifier.border(
                                width = 0.7.dp,
                                color = colors.content.copy(alpha = if (theme.darkMode) 0.12f else 0.08f),
                                shape = RoundedCornerShape(
                                    topStart = if (replyTitle == null) 24.dp else 0.dp,
                                    topEnd = if (replyTitle == null) 24.dp else 0.dp,
                                    bottomStart = if (attachments != null) 0.dp else 24.dp,
                                    bottomEnd = if (attachments != null) 0.dp else 24.dp
                                )
                            )
                        )
""")
# Replace the complete color function by its stable declaration boundary.
bubble_path = root / bubble
bubble_source = bubble_path.read_text(encoding="utf-8")
function_start = bubble_source.find("@Composable\nprivate fun messageBubbleColors(isOut: Boolean): MessageBubbleColors {")
if function_start < 0:
    function_start = bubble_source.find("private fun messageBubbleColors(isOut: Boolean): MessageBubbleColors {")
if function_start < 0:
    raise RuntimeError(f"{bubble}: messageBubbleColors declaration not found")
preview_start = bubble_source.find("@FastPreview", function_start)
if preview_start < 0:
    raise RuntimeError(f"{bubble}: @FastPreview boundary after messageBubbleColors not found")
new_function = """@Composable
private fun messageBubbleColors(isOut: Boolean): MessageBubbleColors {
    val dark = true // YAGODKA NEXT 2.0 enforces the dark brand palette.
    return if (isOut) {
        val outgoing = if (dark) YagodkaDesignTokens.Violet.copy(alpha = 0.24f) else Color(0xFFF0E4FF)
        val outgoingReply = if (dark) YagodkaDesignTokens.PlumSurface else Color(0xFFE4D5F5)
        MessageBubbleColors(
            container = outgoing,
            content = if (dark) Color.White else Color(0xFF352443),
            replyContainer = outgoing,
            replyInnerContainer = outgoingReply,
            replyTitle = if (dark) YagodkaDesignTokens.VioletSoft else Color(0xFF7544A8),
            replyText = if (dark) Color(0xFFE9DDF8) else Color(0xFF51405F)
        )
    } else {
        val incoming = if (dark) YagodkaDesignTokens.PlumElevated else Color(0xFFF5F0F4)
        val incomingReply = if (dark) YagodkaDesignTokens.PlumSurface else Color(0xFFECE4EB)
        MessageBubbleColors(
            container = incoming,
            content = if (dark) Color(0xFFF5EEF6) else Color(0xFF302833),
            replyContainer = incoming,
            replyInnerContainer = incomingReply,
            replyTitle = if (dark) YagodkaDesignTokens.Strawberry else Color(0xFF7544A8),
            replyText = if (dark) Color(0xFFE7DFF0) else Color(0xFF514752)
        )
    }
}

"""
bubble_path.write_text(bubble_source[:function_start] + new_function + bubble_source[preview_start:], encoding="utf-8")


reply = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/ReplyContainer.kt"
rep(reply,
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\n")
rep(reply,
    "import androidx.compose.foundation.layout.Column\n",
    "import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Box\n")
rep(reply,
    "import androidx.compose.foundation.layout.heightIn\n",
    "import androidx.compose.foundation.layout.heightIn\nimport androidx.compose.foundation.layout.width\n")
rep(reply,
    "import androidx.compose.material3.Surface\n",
    "import androidx.compose.material3.Surface\n")
rep(reply,
    """    val shape = RoundedCornerShape(
        topStart = 24.dp,
        topEnd = 24.dp,
        bottomStart = 0.dp,
        bottomEnd = 0.dp
    )
""",
    """    val shape = RoundedCornerShape(
        topStart = 20.dp,
        topEnd = 20.dp,
        bottomStart = 0.dp,
        bottomEnd = 0.dp
    )
""")
rep(reply,
    """            .clip(shape)
            .background(backgroundColor)
            .padding(horizontal = 8.dp),
""",
    """            .clip(shape)
            .background(backgroundColor)
            .border(0.7.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.18f), shape)
            .padding(horizontal = 12.dp, vertical = 4.dp),
""")
# Replace the leading reply icon using stable composable boundaries.
reply_path = root / reply
reply_source = reply_path.read_text(encoding="utf-8")
row_start = reply_source.find("    Row(")
column_start = reply_source.find("        Column(", row_start)
if row_start < 0 or column_start < 0:
    raise RuntimeError(f"{reply}: reply row/column boundaries not found")
icon_start = reply_source.find("        Icon(", row_start, column_start)
if icon_start < 0:
    raise RuntimeError(f"{reply}: leading reply icon not found")
icon_block = """        Surface(
            modifier = Modifier.size(30.dp),
            shape = CircleShape,
            color = MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
        ) {
            Box(contentAlignment = Alignment.Center) {
                Icon(
                    painter = painterResource(R.drawable.ic_reply_round_24),
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(18.dp)
                )
            }
        }

"""
reply_path.write_text(reply_source[:icon_start] + icon_block + reply_source[column_start:], encoding="utf-8")

rep(reply,
    """                style = MaterialTheme.typography.labelLarge,
""",
    """                style = MaterialTheme.typography.labelLarge,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
""")
rep(reply,
    """                style = MaterialTheme.typography.bodySmall,
""",
    """                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
""")

print("Messages 2.0 visual pass applied: custom outgoing/incoming plum palette, refined bubble geometry, subtle incoming outline and updated reply preview.")
