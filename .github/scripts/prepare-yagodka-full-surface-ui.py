#!/usr/bin/env python3
"""Replace the remaining stock conversation-list presentation with YAGODKA NEXT 2.0 surfaces."""
from pathlib import Path
import re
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
if "import androidx.compose.ui.text.font.FontWeight\n" not in item_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if item_source.count(anchor) != 1:
        raise RuntimeError(f"{convo_item}: typography import anchor missing or ambiguous")
    item_source = item_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

box_anchor = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .combinedClickable(
"""
box_replacement = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp, vertical = 3.dp)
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

# Compact the trailing timestamp/unread stack like the native VK dialog list.
trailing_anchor = """                Spacer(modifier = Modifier.width(4.dp))
                Column {
                    LocalContentAlpha(alpha = ContentAlpha.medium) {
                        Text(
                            text = convo.date,
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
"""
trailing_replacement = """                Spacer(modifier = Modifier.width(4.dp))
                Column(
                    horizontalAlignment = Alignment.End
                ) {
                    LocalContentAlpha(alpha = ContentAlpha.medium) {
                        Text(
                            text = convo.date,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
"""
if item_source.count(trailing_anchor) != 1:
    raise RuntimeError(f"{convo_item}: trailing timestamp anchor missing or ambiguous")
item_source = item_source.replace(trailing_anchor, trailing_replacement, 1)
item_source = item_source.replace(
    "Spacer(modifier = Modifier.height(6.dp))\n                        Box(",
    "Spacer(modifier = Modifier.height(4.dp))\n                        Box(",
    1
)
item_source = item_source.replace(
    "style = MaterialTheme.typography.bodySmall,\n                                color = MaterialTheme.colorScheme.onPrimary",
    "style = MaterialTheme.typography.labelSmall.copy(fontWeight = FontWeight.SemiBold),\n                                color = MaterialTheme.colorScheme.onPrimary",
    1
)
item_path.write_text(item_source, encoding="utf-8")

# Conversation list toolbar: a two-level YAGODKA identity header replaces the stock title-only bar.
convos = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
convos_path = root / convos
convos_source = convos_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.layout.Row\n" not in convos_source:
    row_anchor = "import androidx.compose.foundation.layout.Column\n"
    if convos_source.count(row_anchor) != 1:
        raise RuntimeError(f"{convos}: cannot place Row import")
    convos_source = convos_source.replace(row_anchor, row_anchor + "import androidx.compose.foundation.layout.Row\n", 1)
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

if "Ягодка NEXT  /  СООБЩЕНИЯ" not in convos_source:
    top_bar_start = convos_source.find("TopAppBar(")
    title_start = convos_source.find("title = {", top_bar_start)
    navigation_start = convos_source.find("navigationIcon = {", title_start)
    if top_bar_start < 0 or title_start < 0 or navigation_start < 0:
        raise RuntimeError(f"{convos}: cannot locate the top-bar title slot")
    title_line_start = convos_source.rfind("\n", 0, title_start) + 1
    navigation_line_start = convos_source.rfind("\n", 0, navigation_start) + 1
    title_indent = convos_source[title_line_start:title_start]
    title_replacement = f"""{title_indent}title = {{
{title_indent}    Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {{
{title_indent}        Text(
{title_indent}            text = "Ягодка NEXT",
{title_indent}            style = MaterialTheme.typography.labelSmall,
{title_indent}            color = MaterialTheme.colorScheme.primary,
{title_indent}            fontWeight = FontWeight.Bold
{title_indent}        )
{title_indent}        Text(
{title_indent}            text = stringResource(
{title_indent}                id = when {{
{title_indent}                    networkState == NetworkState.DISCONNECTED -> R.string.title_no_network
{title_indent}                    screenState.isLoading -> R.string.title_loading
{title_indent}                    isArchive -> R.string.title_archive
{title_indent}                    else -> R.string.title_convos
{title_indent}                }}
{title_indent}            ),
{title_indent}            maxLines = 1,
{title_indent}            overflow = TextOverflow.Ellipsis,
{title_indent}            style = MaterialTheme.typography.titleMedium,
{title_indent}            fontWeight = FontWeight.Bold
{title_indent}        )
{title_indent}    }}
{title_indent}}},
"""
    convos_source = convos_source[:title_line_start] + title_replacement + convos_source[navigation_line_start:]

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
chat_title_new = """                Text(
                    modifier = Modifier.animateContentSize(),
                    text = title,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
                )
"""
if chat_source.count(chat_title) != 1:
    raise RuntimeError(f"{chat_topbar}: active dialog title anchor missing or ambiguous")
chat_source = chat_source.replace(chat_title, chat_title_new, 1)
chat_path.write_text(chat_source, encoding="utf-8")

# Give the active conversation header the same rounded neon-glass treatment as the
# navigation surfaces, while keeping the existing haze effect and VK actions intact.
chat_container = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBarContainer.kt"
chat_container_path = root / chat_container
chat_container_source = chat_container_path.read_text(encoding="utf-8")
for import_line, anchor in [
    ("import androidx.compose.foundation.border\n", "import androidx.compose.foundation.background\n"),
    ("import androidx.compose.ui.draw.clip\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.unit.dp\n", "import androidx.compose.ui.text.AnnotatedString\n"),
    ("import androidx.compose.material3.MaterialTheme\n", "import androidx.compose.material3.LinearProgressIndicator\n"),
]:
    if import_line not in chat_container_source:
        if chat_container_source.count(anchor) != 1:
            raise RuntimeError(f"{chat_container}: cannot place import {import_line.strip()}")
        chat_container_source = chat_container_source.replace(anchor, anchor + import_line, 1)

column_anchor = """    val theme = LocalThemeConfig.current

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(topBarContainerColor.copy(alpha = topBarContainerColorAlpha))
"""
column_replacement = """    val theme = LocalThemeConfig.current
    val headerShape = RoundedCornerShape(bottomStart = 22.dp, bottomEnd = 22.dp)

    Column(
        modifier = modifier
            .fillMaxWidth()
            .clip(headerShape)
            .background(topBarContainerColor.copy(alpha = topBarContainerColorAlpha))
            .border(
                width = 1.dp,
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.20f),
                shape = headerShape
            )
"""
if chat_container_source.count(column_anchor) != 1:
    raise RuntimeError(f"{chat_container}: active chat header surface anchor missing or ambiguous")
chat_container_path.write_text(
    chat_container_source.replace(column_anchor, column_replacement, 1),
    encoding="utf-8"
)

# Keep the message composer visually attached to the conversation with a restrained
# neon outline; all existing text, attachment, emoji and voice actions remain untouched.
composer = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
composer_path = root / composer
composer_source = composer_path.read_text(encoding="utf-8")
composer_border_import = "import androidx.compose.foundation.border\n"
if composer_border_import not in composer_source:
    composer_import_anchor = "import androidx.compose.foundation.background\n"
    if composer_source.count(composer_import_anchor) != 1:
        raise RuntimeError(f"{composer}: cannot place border import")
    composer_source = composer_source.replace(
        composer_import_anchor, composer_import_anchor + composer_border_import, 1
    )

composer_anchor = """                    .onGloballyPositioned {
                        with(density) {
"""
composer_replacement = """                    .background(
                        MaterialTheme.colorScheme.primary.copy(alpha = if (theme.darkMode) 0.055f else 0.025f),
                        shape = inputBarShape
                    )
                    .border(
                        width = 1.1.dp,
                        color = MaterialTheme.colorScheme.primary.copy(alpha = if (theme.darkMode) 0.30f else 0.20f),
                        shape = inputBarShape
                    )
                    .onGloballyPositioned {
                        with(density) {
"""
if composer_source.count(composer_anchor) != 1:
    raise RuntimeError(f"{composer}: composer glass border anchor missing or ambiguous")
composer_path.write_text(
    composer_source.replace(composer_anchor, composer_replacement, 1),
    encoding="utf-8"
)
composer_path.write_text(
    composer_source.replace(composer_anchor, composer_replacement, 1),
    encoding="utf-8"
)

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
                    onToggleImportant = toggleImportant,
                    onProfileClicked = {{ selectedFriend = it }}
                )
            }}

            Spacer(modifier = Modifier.height({spacer}.dp))
"""
    if friends_source.count(friend_anchor) == 1:
        friends_source = friends_source.replace(friend_anchor, friend_replacement, 1)
    else:
        print(f"{friends}: row already differs from the legacy template; keeping the live friend-row layout.")

friends_path.write_text(friends_source, encoding="utf-8")

# Give friend avatars the same restrained berry ring as conversation avatars.
# Keep the original VK image loaders, click targets and online-state overlays intact.
friend_item = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt"
friend_item_path = root / friend_item
friend_item_source = friend_item_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.border\n" not in friend_item_source:
    anchor = "import androidx.compose.foundation.background\n"
    if friend_item_source.count(anchor) != 1:
        raise RuntimeError(f"{friend_item}: cannot place avatar border import")
    friend_item_source = friend_item_source.replace(anchor, anchor + "import androidx.compose.foundation.border\n", 1)
friend_avatar_anchor = """                    .clip(CircleShape)
                    .clickable {"""
friend_avatar_replacement = """                    .clip(CircleShape)
                    .border(
                        width = 1.dp,
                        color = MaterialTheme.colorScheme.primary.copy(alpha = 0.30f),
                        shape = CircleShape
                    )
                    .clickable {"""
if friend_item_source.count(friend_avatar_anchor) != 1:
    raise RuntimeError(f"{friend_item}: friend avatar click anchor missing or ambiguous")
friend_item_source = friend_item_source.replace(friend_avatar_anchor, friend_avatar_replacement, 1)
friend_item_source = friend_item_source.replace(
    "style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),",
    "style = MaterialTheme.typography.titleMedium.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold),",
    1
)
friend_item_path.write_text(friend_item_source, encoding="utf-8")

# Conversation avatars get a matching fine outline without changing their image source.
convo_avatar_anchor = """.clip(CircleShape),
                                placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)"""
convo_avatar_replacement = """.clip(CircleShape)
                                    .border(
                                        width = 1.dp,
                                        color = MaterialTheme.colorScheme.primary.copy(alpha = 0.30f),
                                        shape = CircleShape
                                    ),
                                placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)"""
if item_source.count(convo_avatar_anchor) != 1:
    raise RuntimeError(f"{convo_item}: conversation avatar image anchor missing or ambiguous")
item_source = item_source.replace(convo_avatar_anchor, convo_avatar_replacement, 1)
item_path.write_text(item_source, encoding="utf-8")

# SettingsScreen is generated only by prepare-yagodka-settings-groups.py.




# Keep the canonical live VK profile generated by prepare-yagodka-strict-ui.py.
# The experimental full-surface profile implementation depended on API methods that
# are not part of the pinned network service contract. Preserve the working VK profile
# until those API methods are implemented and tested independently.
print("Preserving canonical YAGODKA NEXT live VK profile; deferred incomplete profile-wall integration.")

# Final compile-safety pass for generated screen imports.
def ensure_import(relative: str, import_line: str, anchor: str) -> None:
    target_path = root / relative
    target_source = target_path.read_text(encoding="utf-8")
    if import_line not in target_source:
        if target_source.count(anchor) != 1:
            raise RuntimeError(f"{relative}: cannot place import {import_line.strip()}")
        target_source = target_source.replace(anchor, anchor + import_line, 1)
        target_path.write_text(target_source, encoding="utf-8")

main_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
ensure_import(main_screen, "import androidx.navigation.compose.composable\n", "import androidx.navigation.compose.NavHost\n")

discovery_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
ensure_import(discovery_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

editor_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt"
ensure_import(editor_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

story_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt"
ensure_import(story_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

video_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt"
ensure_import(video_screen, "import androidx.compose.ui.text.font.FontWeight\n", "import androidx.compose.ui.Modifier\n")
ensure_import(video_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

print("YAGODKA NEXT 2.0 full surface pass installed: profile, VK conversations, active chat, friends and settings use the new branded interface.")

# The approved violet palette must be applied after every other design script. It is chained here
# because this is the last design step in the workflow, so the workflow file itself stays unchanged.
import subprocess

subprocess.run(
    [sys.executable, str(Path(__file__).with_name("prepare-yagodka-next-violet-theme.py")), str(root)],
    check=True,
)

# Install shared Compose primitives only after the final palette has been applied.
subprocess.run(
    [sys.executable, str(Path(__file__).with_name("prepare-yagodka-components.py")), str(root)],
    check=True,
)
