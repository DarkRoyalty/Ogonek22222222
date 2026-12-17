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
    """                        .clip(
                            RoundedCornerShape(
                                topStart = if (replyTitle == null) 24.dp else 0.dp,
                                topEnd = if (replyTitle == null) 24.dp else 0.dp,
                                bottomStart = if (attachments != null) 0.dp else 24.dp,
                                bottomEnd = if (attachments != null) 0.dp else 24.dp
                            )
                        )
                        .background(colors.container)
""",
    """                        .clip(
                            RoundedCornerShape(
                                topStart = if (replyTitle == null) 22.dp else 0.dp,
                                topEnd = if (replyTitle == null) 22.dp else 0.dp,
                                bottomStart = if (attachments != null) 9.dp else 22.dp,
                                bottomEnd = if (attachments != null) 9.dp else 22.dp
                            )
                        )
                        .background(colors.container)
                        .then(
                            if (isOut) Modifier else Modifier.border(
                                width = 0.7.dp,
                                color = colors.content.copy(alpha = if (theme.darkMode) 0.12f else 0.08f),
                                shape = RoundedCornerShape(
                                    topStart = if (replyTitle == null) 22.dp else 0.dp,
                                    topEnd = if (replyTitle == null) 22.dp else 0.dp,
                                    bottomStart = if (attachments != null) 9.dp else 22.dp,
                                    bottomEnd = if (attachments != null) 9.dp else 22.dp
                                )
                            )
                        )
""")
rep(bubble,
    """private fun messageBubbleColors(isOut: Boolean): MessageBubbleColors {
    return if (isOut) {
        val containerColor = MaterialTheme.colorScheme.primaryContainer

        MessageBubbleColors(
            container = containerColor,
            content = MaterialTheme.colorScheme.onPrimaryContainer,
            replyContainer = containerColor,
            replyInnerContainer = MaterialTheme.colorScheme.background.copy(
                if (isSystemInDarkTheme()) 0.3f else 0.45f
            ),
            replyTitle = MaterialTheme.colorScheme.primary,
            replyText = MaterialTheme.colorScheme.onBackground
        )
    } else {
        val containerColor = MaterialTheme.colorScheme.surfaceContainer

        MessageBubbleColors(
            container = containerColor,
            content = MaterialTheme.colorScheme.onSurface,
            replyContainer = containerColor,
            replyInnerContainer = MaterialTheme.colorScheme.surfaceColorAtElevation(20.dp),
            replyTitle = MaterialTheme.colorScheme.primary,
            replyText = MaterialTheme.colorScheme.onBackground
        )
    }
}
""",
    """private fun messageBubbleColors(isOut: Boolean): MessageBubbleColors {
    val dark = LocalThemeConfig.current.darkMode
    return if (isOut) {
        val outgoing = if (dark) Color(0xFF71334F) else Color(0xFFF4D8E3)
        val outgoingReply = if (dark) Color(0xFF51263A) else Color(0xFFEBC5D4)
        MessageBubbleColors(
            container = outgoing,
            content = if (dark) Color(0xFFFFF2F7) else Color(0xFF452333),
            replyContainer = outgoing,
            replyInnerContainer = outgoingReply,
            replyTitle = if (dark) Color(0xFFFFB5CE) else Color(0xFF8D3159),
            replyText = if (dark) Color(0xFFFFE5EE) else Color(0xFF563447)
        )
    } else {
        val incoming = if (dark) Color(0xFF29232D) else Color(0xFFF5F0F4)
        val incomingReply = if (dark) Color(0xFF352A37) else Color(0xFFECE4EB)
        MessageBubbleColors(
            container = incoming,
            content = if (dark) Color(0xFFF5EEF6) else Color(0xFF302833),
            replyContainer = incoming,
            replyInnerContainer = incomingReply,
            replyTitle = if (dark) Color(0xFFFFA9C7) else Color(0xFF963B62),
            replyText = if (dark) Color(0xFFE7DCE9) else Color(0xFF514752)
        )
    }
}
""")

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
rep(reply,
    """        Icon(
            painter = painterResource(R.drawable.ic_reply_round_24),
            contentDescription = null,
            tint = MaterialTheme.colorScheme.primary
        )
""",
    """        Surface(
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
""")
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
