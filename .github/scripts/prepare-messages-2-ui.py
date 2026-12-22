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
    "    onBubbleWidthChange: (Int) -> Unit = {},\n) {",
    "    onBubbleWidthChange: (Int) -> Unit = {},\n    isGroupStart: Boolean = true,\n    isGroupEnd: Boolean = true,\n) {")
rep(bubble,
    """                        .clip(
                            RoundedCornerShape(
                                topStart = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                topEnd = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                bottomStart = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp,
                                bottomEnd = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp
                            )
                        )
""",
    """                        .clip(
                            RoundedCornerShape(
                                topStart = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                topEnd = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                bottomStart = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp,
                                bottomEnd = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp
                            )
                        )
""")
rep(bubble,
    "import androidx.compose.foundation.background\n",
    "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\nimport androidx.compose.foundation.layout.padding\n")
rep(bubble,
    """                        .background(colors.container)
""",
    """                        .background(colors.container)
                        .border(
                            width = 0.9.dp,
                            color = MaterialTheme.colorScheme.primary.copy(
                                alpha = if (isOut) 0.28f else if (theme.darkMode) 0.16f else 0.10f
                            ),
                            shape = RoundedCornerShape(
                                topStart = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                topEnd = if (!isGroupStart) 9.dp else if (replyTitle == null) 24.dp else 0.dp,
                                bottomStart = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp,
                                bottomEnd = if (!isGroupEnd) 9.dp else if (attachments != null) 0.dp else 24.dp
                            )
                        )
                        .padding(horizontal = 8.dp, vertical = 4.dp)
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
    val dark = LocalThemeConfig.current.darkMode
    return if (isOut) {
        val outgoing = if (dark) Color(0xFF45236F) else Color(0xFFF4D8E3)
        val outgoingReply = if (dark) Color(0xFF35244F) else Color(0xFFEBC5D4)
        MessageBubbleColors(
            container = outgoing,
            content = if (dark) Color(0xFFFFF2F7) else Color(0xFF452333),
            replyContainer = outgoing,
            replyInnerContainer = outgoingReply,
            replyTitle = if (dark) Color(0xFFD8C2FF) else Color(0xFF8D3159),
            replyText = if (dark) Color(0xFFF0E8FF) else Color(0xFF563447)
        )
    } else {
        val incoming = if (dark) Color(0xFF241A38) else Color(0xFFF5F0F4)
        val incomingReply = if (dark) Color(0xFF302442) else Color(0xFFECE4EB)
        MessageBubbleColors(
            container = incoming,
            content = if (dark) Color(0xFFF5EEF6) else Color(0xFF302833),
            replyContainer = incoming,
            replyInnerContainer = incomingReply,
            replyTitle = if (dark) Color(0xFFC9B6F0) else Color(0xFF963B62),
            replyText = if (dark) Color(0xFFE7DCE9) else Color(0xFF514752)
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

# Give document and link attachments their own compact YAGODKA cards.
for attachment_file in (
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/File.kt",
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/Link.kt",
):
    rep(attachment_file,
        "import androidx.compose.foundation.background\n",
        "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\n")
    rep(attachment_file,
        """            .heightIn(min = 48.dp)
            .padding(horizontal = 8.dp)
            .clip(RoundedCornerShape(4.dp))
            .combinedClickable(""",
        """            .heightIn(min = 56.dp)
            .padding(horizontal = 8.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surfaceColorAtElevation(2.dp))
            .border(
                width = 1.dp,
                color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f),
                shape = RoundedCornerShape(14.dp)
            )
            .combinedClickable(""") if attachment_file.endswith("File.kt") else rep(attachment_file,
        """            .heightIn(min = 56.dp)
            .padding(horizontal = 8.dp)
            .clip(RoundedCornerShape(4.dp))
            .combinedClickable(""",
        """            .heightIn(min = 60.dp)
            .padding(horizontal = 8.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surfaceColorAtElevation(2.dp))
            .border(
                width = 1.dp,
                color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f),
                shape = RoundedCornerShape(14.dp)
            )
            .combinedClickable(""")
# Make timestamps quieter and more legible without changing their meaning.
date_status = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/DateStatus.kt"
rep(date_status,
    "import androidx.compose.material3.Text\n",
    "import androidx.compose.material3.Text\nimport androidx.compose.ui.text.font.FontWeight\nimport androidx.compose.ui.unit.sp\n")
rep(date_status,
    """            style = MaterialTheme.typography.labelSmall
""",
    """            style = MaterialTheme.typography.labelSmall,
            fontSize = 10.sp,
            fontWeight = FontWeight.Medium,
            letterSpacing = 0.1.sp
""")

print("Messages 2.0 visual pass applied: plum bubbles, grouped geometry, compact timestamps, attachment cards and refined reply preview.")
