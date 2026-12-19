#!/usr/bin/env python3
"""Replace the remaining stock conversation-list presentation with YAGODKA NEXT 2.0 surfaces."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Conversation list: each real VK dialog becomes an individually surfaced glass row.
convo_item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
item_path = root / convo_item
item_source = item_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.border\n" not in item_source:
    anchor = "import androidx.compose.foundation.background\n"
    if item_source.count(anchor) != 1:
        raise RuntimeError(f"{convo_item}: background import anchor missing or ambiguous")
    item_source = item_source.replace(anchor, anchor + "import androidx.compose.foundation.border\n", 1)

box_anchor = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .combinedClickable(
"""
box_replacement = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(24.dp))
            .background(MaterialTheme.colorScheme.surface.copy(alpha = 0.78f))
            .border(
                width = 1.dp,
                color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f),
                shape = RoundedCornerShape(24.dp)
            )
            .combinedClickable(
"""
if item_source.count(box_anchor) != 1:
    raise RuntimeError(f"{convo_item}: outer conversation row anchor missing or ambiguous")
item_source = item_source.replace(box_anchor, box_replacement, 1)

# Keep the VK unread/expanded signal, but make its tint an accent wash rather than a stock elevation fill.
item_source = item_source.replace(
    ".background(MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp))",
    ".background(MaterialTheme.colorScheme.primary.copy(alpha = 0.075f))",
    1
)
# Reduce the stock list's large vertical rhythm while keeping touch targets comfortable.
item_source = item_source.replace(
    "Spacer(modifier = Modifier.height(8.dp))\n            Row(modifier = Modifier.fillMaxWidth())",
    "Spacer(modifier = Modifier.height(7.dp))\n            Row(modifier = Modifier.fillMaxWidth())",
    1
)
item_source = item_source.replace(
    "Spacer(modifier = Modifier.height(bottomSpacerHeight))",
    "Spacer(modifier = Modifier.height(bottomSpacerHeight))",
    1
)
item_path.write_text(item_source, encoding="utf-8")

# Conversation list toolbar: a two-level YAGODKA identity header replaces the stock title-only bar.
convos = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
convos_path = root / convos
convos_source = convos_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.unit.sp\n" not in convos_source:
    anchor = "import androidx.compose.ui.unit.dp\n"
    if convos_source.count(anchor) != 1:
        raise RuntimeError(f"{convos}: dp import anchor missing or ambiguous")
    convos_source = convos_source.replace(anchor, anchor + "import androidx.compose.ui.unit.sp\n", 1)
if "import androidx.compose.ui.text.font.FontWeight\n" not in convos_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if convos_source.count(anchor) != 1:
        raise RuntimeError(f"{convos}: typography import anchor missing or ambiguous")
    convos_source = convos_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

title_anchor = """                    title = {
                        Text(
                            text = stringResource(
                                id = when {
                                    networkState == NetworkState.DISCONNECTED -> R.string.title_no_network
                                    screenState.isLoading -> R.string.title_loading
                                    isArchive -> R.string.title_archive
                                    else -> R.string.title_convos
                                }
                            ),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.headlineSmall
                        )
                    },
"""
title_replacement = """                    title = {
                        Column(verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)) {
                            Text(
                                text = if (isArchive) "ЛИЧНОЕ ПРОСТРАНСТВО  /  АРХИВ" else "YAGODKA NEXT  /  MESSAGES",
                                color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.labelSmall,
                                fontWeight = FontWeight.ExtraBold,
                                letterSpacing = 1.15.sp
                            )
                            Text(
                                text = stringResource(
                                    id = when {
                                        networkState == NetworkState.DISCONNECTED -> R.string.title_no_network
                                        screenState.isLoading -> R.string.title_loading
                                        isArchive -> R.string.title_archive
                                        else -> R.string.title_convos
                                    }
                                ),
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                style = MaterialTheme.typography.titleLarge,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    },
"""
if convos_source.count(title_anchor) != 1:
    raise RuntimeError(f"{convos}: top-bar title anchor missing or ambiguous")
convos_source = convos_source.replace(title_anchor, title_replacement, 1)

scaffold_anchor = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets.statusBars,
"""
scaffold_replacement = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets.statusBars,
"""
if convos_source.count(scaffold_anchor) != 1:
    raise RuntimeError(f"{convos}: scaffold surface anchor missing or ambiguous")
convos_source = convos_source.replace(scaffold_anchor, scaffold_replacement, 1)
convos_path.write_text(convos_source, encoding="utf-8")


# Active conversation: add a compact product identity above the live VK dialog title.
chat_topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
chat_path = root / chat_topbar
chat_source = chat_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.unit.sp\n" not in chat_source:
    anchor = "import androidx.compose.ui.unit.dp\n"
    if chat_source.count(anchor) != 1:
        raise RuntimeError(f"{chat_topbar}: dp import anchor missing or ambiguous")
    chat_source = chat_source.replace(anchor, anchor + "import androidx.compose.ui.unit.sp\n", 1)

chat_title = """                Text(
                    modifier = Modifier.animateContentSize(),
                    text = title,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.headlineSmall
                )
"""
chat_title_new = """                androidx.compose.foundation.layout.Column(
                    verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)
                ) {
                    Text(
                        "YAGODKA NEXT  /  CONVERSATION",
                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.ExtraBold,
                        letterSpacing = 1.05.sp,
                        maxLines = 1
                    )
                    Text(
                        modifier = Modifier.animateContentSize(),
                        text = title,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
                    )
                }
"""
if chat_source.count(chat_title) != 1:
    raise RuntimeError(f"{chat_topbar}: active dialog title anchor missing or ambiguous")
chat_source = chat_source.replace(chat_title, chat_title_new, 1)
chat_path.write_text(chat_source, encoding="utf-8")

# Friends: turn the live VK friend rows into compact, individually surfaced cards.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends
friends_source = friends_path.read_text(encoding="utf-8")
for import_line, after in [
    ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.foundation.layout.Column\n"),
    ("import androidx.compose.foundation.BorderStroke\n", "import androidx.compose.foundation.layout.Column\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.CircularProgressIndicator\n"),
    ("import androidx.compose.material3.MaterialTheme\n", "import androidx.compose.material3.CircularProgressIndicator\n"),
]:
    if import_line not in friends_source:
        if friends_source.count(after) != 1:
            raise RuntimeError(f"{friends}: import anchor missing or ambiguous: {after.strip()}")
        friends_source = friends_source.replace(after, after + import_line, 1)

friend_rows = [
    (
        """                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = true,
                    onToggleImportant = toggleImportant,
                    onProfileClicked = { selectedFriend = it }
                )
                Spacer(modifier = Modifier.height(12.dp))
""",
        12
    ),
    (
        """            FriendItem(
                friend = friend,
                maxLines = maxLines,
                onPhotoClicked = onPhotoClicked,
                onMessageClicked = onMessageClicked,
                isImportant = false,
                onToggleImportant = toggleImportant,
                onProfileClicked = { selectedFriend = it }
            )

            Spacer(modifier = Modifier.height(16.dp))
""",
        16
    ),
]
for friend_anchor, spacer in friend_rows:
    friend_replacement = f"""            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp),
                shape = RoundedCornerShape(22.dp),
                color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                border = BorderStroke(
                    1.dp,
                    MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f)
                )
            ) {{
                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = {str(spacer == 12).lower()},
                    onToggleImportant = toggleImportant
                )
            }}

            Spacer(modifier = Modifier.height({spacer}.dp))
"""
    if friends_source.count(friend_anchor) != 1:
        raise RuntimeError(f"{friends}: friend row anchor missing or ambiguous")
    friends_source = friends_source.replace(friend_anchor, friend_replacement, 1)

friends_path.write_text(friends_source, encoding="utf-8")


# Settings: use the same branded title hierarchy as the rest of the new application shell.
settings = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings_path = root / settings
settings_source = settings_path.read_text(encoding="utf-8")
for import_line, after in [
    ("import androidx.compose.foundation.layout.Arrangement\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.foundation.layout.Column\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.foundation.BorderStroke\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.material3.OutlinedTextField\n", "import androidx.compose.material3.Scaffold\n"),
    ("import androidx.compose.ui.graphics.Color\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.unit.dp\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n"),
]:
    if import_line not in settings_source:
        if settings_source.count(after) != 1:
            raise RuntimeError(f"{settings}: import anchor missing or ambiguous: {after.strip()}")
        settings_source = settings_source.replace(after, after + import_line, 1)
if "import androidx.compose.ui.text.font.FontWeight\n" not in settings_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if settings_source.count(anchor) != 1:
        raise RuntimeError(f"{settings}: typography import anchor missing or ambiguous")
    settings_source = settings_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

settings_title = """                title = {
                    Text(
                        text = stringResource(id = R.string.title_settings),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.headlineSmall
                    )
                },
"""
settings_title_new = """                title = {
                    Column(verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)) {
                        Text(
                            "YAGODKA NEXT  /  PERSONAL",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.ExtraBold,
                            letterSpacing = 1.15.sp
                        )
                        Text(
                            text = stringResource(id = R.string.title_settings),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold
                        )
                    }
                },
"""
if settings_source.count(settings_title) != 1:
    raise RuntimeError(f"{settings}: top-bar title anchor missing or ambiguous")
settings_source = settings_source.replace(settings_title, settings_title_new, 1)
settings_scaffold = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets.statusBars,
"""
settings_scaffold_new = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets.statusBars,
"""
if settings_source.count(settings_scaffold) != 1:
    raise RuntimeError(f"{settings}: scaffold surface anchor missing or ambiguous")
settings_source = settings_source.replace(settings_scaffold, settings_scaffold_new, 1)
settings_path.write_text(settings_source, encoding="utf-8")

print("YAGODKA NEXT 2.0 full surface pass installed: VK conversations, active chat, friends and settings now use the new branded interface.")
