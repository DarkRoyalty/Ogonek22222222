#!/usr/bin/env python3
"""Generate compact VK-style conversation rows using existing VK presentation data."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> str:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    return source.replace(old, new, 1)


def add_import(relative: str, line: str, anchor: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if line in source:
        return
    if source.count(anchor) != 1:
        raise RuntimeError(f"{relative}: import anchor missing or ambiguous: {anchor.strip()}")
    path.write_text(source.replace(anchor, anchor + line, 1), encoding="utf-8")


# Compact the live VK dialog row. The original VK mapper, click handlers, options,
# avatar sources, presence flag, timestamp and unread count remain authoritative.
item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
add_import(item, "import androidx.compose.ui.draw.shadow\n", "import androidx.compose.ui.draw.clip\n")
add_import(item, "import androidx.compose.ui.graphics.Brush\n", "import androidx.compose.ui.graphics.Color\n")

replace_once(
    item,
    """.padding(horizontal = 8.dp, vertical = 3.dp)
            .combinedClickable(""",
    """.padding(horizontal = 16.dp)
            .combinedClickable(""",
    "compact outer row padding"
)
replace_once(
    item,
    """        Column(modifier = Modifier.fillMaxWidth()) {
            Spacer(modifier = Modifier.height(7.dp))
            Row(modifier = Modifier.fillMaxWidth()) {""",
    """        Column(modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {""",
    "compact row container"
)
replace_once(
    item,
    """                Spacer(modifier = Modifier.width(16.dp))
                Box(modifier = Modifier.size(56.dp)) {""",
    """                Box(modifier = Modifier.size(50.dp)) {""",
    "50dp avatar"
)
replace_once(
    item,
    """                Spacer(modifier = Modifier.width(16.dp))

                Column(
                    modifier = Modifier.weight(1f)
                ) {""",
    """                Spacer(modifier = Modifier.width(12.dp))

                Column(
                    modifier = Modifier.weight(1f)
                ) {""",
    "avatar-to-text spacing"
)
replace_once(
    item,
    """                        minLines = 1,
                        maxLines = maxLines,
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),""",
    """                        minLines = 1,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontSize = 15.sp,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold,
                            lineHeight = 18.sp
                        ),
                        color = Color.White,""",
    "single-line conversation title"
)
# Preserve existing local aliases, labels and archive metadata; compact styling does not disable organizer features.
replace_once(
    item,
    """                                    minLines = 1,
                                    maxLines = maxLines,
                                    style = MaterialTheme.typography.bodyLarge,
                                    overflow = TextOverflow.Ellipsis""",
    """                                    minLines = 1,
                                    maxLines = 1,
                                    style = MaterialTheme.typography.bodySmall.copy(
                                        fontSize = 13.sp,
                                        lineHeight = 16.sp
                                    ),
                                    color = Color(0xFFB8A8C2),
                                    overflow = TextOverflow.Ellipsis""",
    "single-line conversation preview"
)
replace_once(
    item,
    """                            text = convo.date,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant""",
    """                            text = convo.date,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.labelSmall.copy(fontSize = 11.sp),
                            color = Color(0xFF7A6A85)""",
    "compact timestamp"
)
replace_once(
    item,
    """.background(MaterialTheme.colorScheme.primary)
                            )
                        }
                    }

                    if (convo.isBirthday)""",
    """.background(Color(0xFF3DDC84))
                            )
                        }
                    }

                    if (convo.isBirthday)""",
    "real online presence indicator"
)
replace_once(
    item,
    """.background(MaterialTheme.colorScheme.primary)
                                .align(Alignment.CenterHorizontally)""",
    """.background(
                                    brush = Brush.linearGradient(
                                        colors = listOf(
                                            Color(0xFFFF4DB8),
                                            Color(0xFFB03AE0),
                                            Color(0xFF7A2BD9)
                                        )
                                    )
                                )
                                .align(Alignment.CenterHorizontally)""",
    "gradient unread badge"
)
replace_once(
    item,
    """                                .clip(CircleShape)
                                .defaultMinSize(
                                    minWidth = 20.dp,
                                    minHeight = 20.dp
                                )
                                .background(
                                    brush = Brush.linearGradient(""",
    """                                .shadow(
                                    elevation = 8.dp,
                                    shape = CircleShape,
                                    ambientColor = Color(0xFFFF4DB8),
                                    spotColor = Color(0xFFB03AE0)
                                )
                                .clip(CircleShape)
                                .defaultMinSize(
                                    minWidth = 20.dp,
                                    minHeight = 20.dp
                                )
                                .background(
                                    brush = Brush.linearGradient(""",
    "unread badge glow"
)

replace_once(
    item,
    """            Spacer(modifier = Modifier.height(bottomSpacerHeight))""",
    """            Spacer(modifier = Modifier.height(if (convo.isExpanded) 4.dp else 0.dp))""",
    "remove idle bottom whitespace"
)

# Keep the real VK online state visible as a small green avatar indicator.
replace_once(
    item,
    """                    if (convo.isOnline) {
                        Box(
                            modifier = Modifier
                                .clip(CircleShape)
                                .size(18.dp)""",
    """                    if (convo.isOnline) {
                        Box(
                            modifier = Modifier
                                .clip(CircleShape)
                                .size(12.dp)""",
    "compact online presence dot"
)
replace_once(
    item,
    ".background(MaterialTheme.colorScheme.primary.copy(alpha = 0.075f))",
    ".background(Brush.linearGradient(listOf(Color(0x12FF4DB8), Color(0x087A2BD9))))",
    "YAGODKA unread glass highlight"
)

replace_once(
    item,
    """                    .clip(
                        RoundedCornerShape(
                            topStart = 34.dp,
                            bottomStart = bottomStartCornerRadius
                        )
                    )
                    .background(MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp))""",
    """                    .clip(
                        RoundedCornerShape(
                            topStart = 34.dp,
                            bottomStart = bottomStartCornerRadius
                        )
                    )
                    .background(Brush.linearGradient(listOf(Color(0x12FF4DB8), Color(0x087A2BD9))))""",
    "YAGODKA unread and active row glass highlight"
)

# Use 99+ for large unread totals without changing the underlying VK unread count.
mapper = "core/domain/src/main/kotlin/dev/meloda/fast/domain/util/ConvoMapper.kt"
replace_once(
    mapper,
    """    convo.unreadCount == 0 -> null
    convo.unreadCount < 1000 -> convo.unreadCount.toString()
    else -> {
        val exp = (ln(convo.unreadCount.toDouble()) / ln(1000.0)).toInt()
        val suffix = "KMBT"[exp - 1]

        val result = convo.unreadCount / 1000.0.pow(exp.toDouble())

        if (result.toLong().toDouble() == result) {
            String.format(Locale.getDefault(), "%.0f%s", result, suffix)
        } else {
            String.format(Locale.getDefault(), "%.1f%s", result, suffix)
        }
    }""",
    """    convo.unreadCount == 0 -> null
    convo.unreadCount <= 99 -> convo.unreadCount.toString()
    else -> "99+" """.rstrip(),
    "99-plus unread formatting"
)

# Add inset separators between compact rows; preserve LazyColumn keys and all click handlers.
list_file = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosList.kt"
add_import(list_file, "import androidx.compose.material3.HorizontalDivider\n", "import androidx.compose.material3.IconButtonDefaults\n")
add_import(list_file, "import androidx.compose.ui.graphics.Color\n", "import androidx.compose.ui.Alignment\n")
add_import(list_file, "import androidx.compose.foundation.layout.padding\n", "import androidx.compose.foundation.layout.height\n")
replace_once(
    list_file,
    """            Spacer(modifier = Modifier.height(8.dp))
        }

        item {
            Column(""",
    """            HorizontalDivider(
                modifier = Modifier.padding(start = 78.dp, end = 16.dp),
                thickness = 1.dp,
                color = Color(0x0FFFFFFF)
            )
            Spacer(modifier = Modifier.height(2.dp))
        }

        item {
            Column(""",
    "inset conversation divider"
)

# Reuse the shared section heading on Friends without changing its navigation or data.
friends_relative = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends_relative
friends_source = friends_path.read_text(encoding="utf-8")
friends_import = "import dev.meloda.fast.ui.components.YagodkaSectionHeader\n"
if friends_import not in friends_source:
    anchor = "package dev.meloda.fast.friends.presentation\n"
    if friends_source.count(anchor) != 1:
        raise RuntimeError(f"{friends_relative}: package declaration anchor missing or ambiguous")
    friends_source = friends_source.replace(anchor, anchor + "\n" + friends_import, 1)
old_header = """            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp, vertical = 10.dp),
                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(5.dp)
            ) {
                Text(
                    text = "YAGODKA NEXT",
                    color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 1.8.sp
                )
                Text(
                    text = "Твои люди",
                    color = MaterialTheme.colorScheme.onBackground,
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Друзья, важные контакты и быстрый переход к общению",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    style = MaterialTheme.typography.bodySmall
                )
            }"""
new_header = """            YagodkaSectionHeader(
                title = "Твои люди",
                subtitle = "Друзья, важные контакты и быстрый переход к общению",
                modifier = Modifier.padding(horizontal = 20.dp, vertical = 10.dp)
            )"""
if friends_source.count(old_header) == 1:
    friends_source = friends_source.replace(old_header, new_header, 1)
elif "YagodkaSectionHeader(" not in friends_source:
    raise RuntimeError(f"{friends_relative}: branded section header anchor missing or ambiguous")
friends_path.write_text(friends_source, encoding="utf-8")

print("Compact YAGODKA NEXT conversation rows generated: 66dp base row, 50dp avatars, one-line text, real online state and gradient unread badges.")
